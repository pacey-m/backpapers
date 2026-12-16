"""Backtest every strategy in strategies/ and write results/ (read by the site).

Usage (from the repo root)::

    .\\.venv\\Scripts\\python run.py              # everything; writes results/
    .\\.venv\\Scripts\\python run.py --only <id>  # DRY RUN: validate + backtest <id> (and its
                                                # benchmark: S&P 500, bitcoin for crypto, the
                                                # dollar basket for forex),
                                                # print checks and stats, write nothing
    .\\.venv\\Scripts\\python run.py --refresh    # force re-download of all market data

Exit code is 0 unless every strategy with code failed (or --only <id> failed).
The ledger is not touched here; track.py does that and then calls the same
functions (report.run_library + report.write_results).
"""
from __future__ import annotations

import argparse
import logging
import sys

from engine import config, data, loader, report


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--only", metavar="ID", help="dry run for one strategy (writes nothing)")
    ap.add_argument("--refresh", action="store_true", help="re-download all market data")
    args = ap.parse_args(argv)
    logging.basicConfig(level=logging.WARNING, format="%(levelname)s %(name)s: %(message)s")

    entries = loader.discover()
    if args.only:
        if args.only not in {e.id for e in entries}:
            print(f"unknown strategy id {args.only!r}; folders: {', '.join(e.id for e in entries)}")
            return 2
        target = next(e for e in entries if e.id == args.only)
        bench = config.CALENDARS[report.calendar_of_meta(target.meta)]["benchmark_id"]   # S&P 500 or bitcoin
        entries = [e for e in entries if e.id in (args.only, bench)]

    market = data.load_market(report.required_tickers(entries), refresh=args.refresh,
                              intraday_tickers=report.required_intraday_tickers(entries))
    print(f"data: {market.prices.shape[1]} tickers, sessions {market.prices.index[0]:%Y-%m-%d}.."
          f"{market.end:%Y-%m-%d}; factors {'to ' + format(market.factors.index[-1], '%Y-%m-%d') if market.factors is not None else 'unavailable'}")
    if market.crypto is not None:
        print(f"crypto: {market.crypto.prices.shape[1]} pairs, every day {market.crypto.prices.index[0]:%Y-%m-%d}.."
              f"{market.crypto.end:%Y-%m-%d}")
    if market.forex is not None:
        print(f"forex: {market.forex.prices.shape[1]} pairs, weekdays {market.forex.prices.index[0]:%Y-%m-%d}.."
              f"{market.forex.end:%Y-%m-%d}" + (f" ({market.forex.carry_error})" if market.forex.carry_error else ""))
    for name, u in market.universes.items():
        print(f"{name}: {u.members.shape[1]} stocks priced, {int(u.members.iloc[-1].sum())} members today; "
              f"{len(u.missing)} former members without prices")
    # A full run reuses unchanged backtests (same code, engine and data); a dry run computes afresh.
    runs = report.run_library(entries, market, cache_dir=None if args.only else config.RUNS_CACHE_DIR)

    if args.only:
        target = next(r for r in runs if r.id == args.only)
        print(f"\nvalidation for {target.id}:")
        for c in (target.validation or {}).get("checks", []):
            print(f"  [{'PASS' if c['passed'] else 'FAIL'}] {c['name']}: {c['detail']}")
        report.print_summary(runs)
        print("\n(dry run: nothing written. Run 'python run.py' or 'python track.py' to write results.)")
        passed = bool((target.validation or {}).get("passed"))
        return 0 if passed and (target.ok or target.status == "not_replicable") else 1

    print(f"backtests: {report.LAST_REUSE}")
    rows = report.write_results(runs, market)
    report.print_summary(runs, rows)
    print(f"\nwrote {config.RESULTS_DIR}")
    attempted = [r for r in runs if r.status != "not_replicable"]
    return 1 if attempted and not any(r.ok for r in attempted) else 0


if __name__ == "__main__":
    sys.exit(main())
