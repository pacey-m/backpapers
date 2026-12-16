"""Daily live tracking: append new ledger rows, then rebuild results/.

Run after the US close (the GitHub Action does it at 22:30 UTC on weekdays)::

    .\\.venv\\Scripts\\python track.py

Steps
1. Update market data through the last completed NYSE session (crypto: through the
   last completed UTC day, so a Monday run also appends Saturday and Sunday rows;
   forex: through the last weekday the ECB has published).
2. Validate and backtest every strategy (report.run_library, as run.py does).
3. For each strategy with meta.status "active" that passed:
   - not yet in ledger/registry.json -> register with live_start = last completed
     session, version 1, code_hash; its CSV starts with a header only;
   - same code and settings -> append rows for sessions strictly after the last
     recorded date, simulated forward from the last recorded holdings;
   - code hash or settings changed -> close the old version (unrecorded sessions
     held with no trades) and start a new version from the NEXT session, so new
     code is never credited with a session that closed before it ran
     (engine/ledger.py: track_strategy).
4. Write results/ (report.write_results) so the site shows the new live data.

Idempotent: a second run on the same day appends nothing. Ledger rows are
never edited or deleted (CLAUDE.md rule 3).
"""
from __future__ import annotations

import argparse
import json
import logging
import sys
from pathlib import Path

from engine import backtest as bt
from engine import config, data, ledger, loader, report


def track_runs(runs: list[report.StrategyRun], market: data.MarketData,
               ledger_dir: Path = config.LEDGER_DIR) -> dict:
    """Update the ledger for every trackable run (through ``market.end``). Returns {id: note}."""
    registry = ledger.read_registry(ledger_dir)
    before = json.dumps(registry, sort_keys=True)
    notes = {}
    for run in runs:
        if run.entry.status != "active":
            continue
        if not run.ok:
            notes[run.id] = f"NOT tracked today: {(run.error or '').splitlines()[0][:200]}"
            continue
        try:
            _, notes[run.id] = ledger.track_strategy(registry, run.id, run.entry.code_hash, run.strategy_cls(),
                                                     market, run.cost_bps, run.result, ledger_dir)
        except bt.StrategyError as exc:  # nothing was written for this strategy
            notes[run.id] = f"NOT tracked today: {str(exc)[:200]}"
    if json.dumps(registry, sort_keys=True) != before or not ledger.registry_path(ledger_dir).exists():
        ledger.write_registry(registry, ledger_dir)
    return notes


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--refresh", action="store_true", help="re-download all market data")
    args = ap.parse_args(argv)
    logging.basicConfig(level=logging.WARNING, format="%(levelname)s %(name)s: %(message)s")
    from pipeline import host
    if host.here() == "github" and not host.allowed():
        print(host.refusal())   # the PC keeps the ledger (pipeline/host.py); never two writers
        return 0

    entries = loader.discover()
    # Also price what the ledger still holds, so a ticker dropped from a universe can be sold
    # (index-universe strategies hold index stocks, which are priced with the index).
    index_ids = {e.id for e in entries if e.meta and any(t in config.UNIVERSES for t in e.meta.get("instruments") or [])}
    tickers = sorted(set(report.required_tickers(entries)) | set(ledger.held_tickers(exclude=index_ids)))
    intraday_ids = {e.id for e in entries if e.meta and e.meta.get("rebalance") == "I"}
    intraday = sorted(set(report.required_intraday_tickers(entries)) | set(ledger.held_tickers(ids=intraday_ids)))
    market = data.load_market(tickers, refresh=args.refresh, intraday_tickers=intraday)
    print(f"last completed session: {market.end:%Y-%m-%d}"
          + (f"; crypto day: {market.crypto.end:%Y-%m-%d}" if market.crypto is not None else "")
          + (f"; forex day: {market.forex.end:%Y-%m-%d}" if market.forex is not None else ""))
    # Kept in config.RUNS_CACHE_DIR: the pipeline's runs later the same day, on the same data,
    # reuse these backtests (the GitHub workflows carry that folder over in their cache).
    runs = report.run_library(entries, market, cache_dir=config.RUNS_CACHE_DIR)
    print(f"backtests: {report.LAST_REUSE}")
    notes = track_runs(runs, market)
    print("\nledger:")
    for sid, note in notes.items():
        print(f"  {sid:38} {note}")
    rows = report.write_results(runs, market)
    report.print_summary(runs, rows)
    attempted = [r for r in runs if r.status != "not_replicable"]
    return 1 if attempted and not any(r.ok for r in attempted) else 0


if __name__ == "__main__":
    sys.exit(main())
