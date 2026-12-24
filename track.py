"""The daily run: backtest the library, add the new days to the live record, write results/.

    python track.py               everything on this machine
    python track.py --shard 3/10  one of 10 machines: backtest and record its share of the strategies
    python track.py --merge       put the shares together: ledger/ and results/

GitHub runs the last two (.github/workflows/daily.yml): the shares at the same time, each into
data/runs-cache/ (its finished backtests) and data/ledger-parts/<k>/ (its records), then --merge.

For every strategy with meta.status "active" that passed validation (engine/ledger.py):

* not in ledger/registry.json yet: registered, live from the last completed session;
* same code and settings: rows for the sessions after its last one, simulated forward from the
  last recorded holdings;
* code or settings changed: the old version ends, the new one starts with the NEXT session, so new
  code is never credited with a session that closed before it ran.

Running it twice adds nothing twice. Recorded rows are never edited or deleted (CLAUDE.md rule 3);
--merge refuses a share that would.
"""
from __future__ import annotations

import argparse
import json
import logging
import os
import shutil
import sys
from pathlib import Path

from engine import backtest as bt
from engine import config, data, ledger, library, loader, report

#: --merge publishes results only if at most this share of the strategies has no finished backtest.
MAX_MISSING = 0.01


def track_runs(runs: list[library.StrategyRun], market: data.MarketData,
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


def backtest_and_record(entries: list, ledger_dir: Path) -> tuple[list[library.StrategyRun], data.MarketData]:
    """Backtest ``entries`` (reusing what has not changed) and add their new rows to ``ledger_dir``."""
    # Also price what the ledger still holds, so a ticker dropped from a universe can be sold
    # (index-universe strategies hold index stocks, which are priced with the index).
    ids = {e.id for e in entries}
    on_index = {e.id for e in entries if e.meta and any(t in config.UNIVERSES for t in e.meta.get("instruments") or [])}
    minute = {e.id for e in entries if e.meta and e.meta.get("rebalance") == "I"}
    tickers = set(library.required_tickers(entries)) | set(ledger.held_tickers(ledger_dir, ids - on_index))
    intraday = set(library.required_intraday_tickers(entries)) | set(ledger.held_tickers(ledger_dir, minute))
    market = data.load_market(sorted(tickers), intraday_tickers=sorted(intraday), with_factors=False)
    for name in ("APCA_API_KEY_ID", "APCA_API_SECRET_KEY"):
        os.environ.pop(name, None)       # the data is loaded: strategy code runs without the keys
    print("data through " + ", ".join(f"{m.calendar} {m.end:%Y-%m-%d}" for m in
                                      (market, market.crypto, market.forex, market.futures) if m is not None))
    runs = library.run_library(entries, market, cache_dir=config.RUNS_CACHE_DIR)
    print(f"backtests: {library.LAST_REUSE}")
    print("\nledger:")
    for sid, note in track_runs(runs, market, ledger_dir).items():
        print(f"  {sid:38} {note}")
    return runs, market


def shard(k: int, n: int) -> int:
    """Machine ``k`` of ``n`` (1 .. n): its strategies' backtests and records."""
    entries = [e for e in loader.discover(config.STRATEGIES_DIR) if library.shard_of(e.id, n) == k - 1]
    part = config.LEDGER_PARTS_DIR / str(k)
    shutil.rmtree(part, ignore_errors=True)
    ledger.copy_part([e.id for e in entries], part, config.LEDGER_DIR)
    runs, _ = backtest_and_record(entries, part)
    (part / "backtests.json").write_text(json.dumps(library.LAST_REUSE), encoding="utf-8")
    keep = {f"{e.id}.run" for e in entries}      # strategies removed, or another machine's by now
    for path in config.RUNS_CACHE_DIR.iterdir():
        if path.name not in keep:
            path.unlink()
    report.print_summary(runs)
    return 0


def merge() -> int:
    """Put the machines' shares together. Exit code 0: results/ is complete, 3: written, but a few
    strategies are missing, 1: too many are missing and results/ was not touched. The records are
    added to the ledger in every case."""
    counts: dict = {}
    for part in sorted(config.LEDGER_PARTS_DIR.iterdir()):
        if not (part / "backtests.json").exists():
            continue                             # it stopped halfway: its days are added next time
        print(f"machine {part.name}: {ledger.absorb_part(part, config.LEDGER_DIR)} records grew")
        for key, x in json.loads((part / "backtests.json").read_text(encoding="utf-8")).items():
            if isinstance(x, dict):
                counts[key] = {r: counts.get(key, {}).get(r, 0) + x.get(r, 0) for r in counts.get(key, {}) | x}
            else:
                counts[key] = counts.get(key, 0) + x
    entries = loader.discover(config.STRATEGIES_DIR)
    runs, missing = library.load_runs(entries, config.RUNS_CACHE_DIR)
    if missing:
        print(f"::warning::no finished backtest for {len(missing)} strategies: {', '.join(missing[:20])}")
    if len(missing) > MAX_MISSING * len(entries) or set(missing) & set(library.BENCHMARK_IDS):
        print("::error::too many strategies are missing: results/ stays as it is")
        return 1
    library.LAST_REUSE.clear()
    library.LAST_REUSE.update(counts)
    report.write_results(runs, data.load_market(["SPY", *config.UNIVERSES]), config.RESULTS_DIR, config.LEDGER_DIR)
    failed = [r for r in runs if r.status == "failed"]
    print(f"results: {len(runs)} strategies, {len(failed)} failed")
    for r in failed:
        print(f"  {r.id}: {(r.error or '').splitlines()[0][:200]}")
    return 3 if missing else 0


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--shard", metavar="K/N", help="only this machine's share of the strategies")
    ap.add_argument("--merge", action="store_true", help="put the shares together")
    args = ap.parse_args(argv)
    logging.basicConfig(level=logging.WARNING, format="%(levelname)s %(name)s: %(message)s")
    from pipeline import host
    if host.here() == "github" and not host.allowed():
        print(host.refusal())   # the PC keeps the ledger (pipeline/host.py); never two writers
        return 0
    if args.shard:
        return shard(*(int(x) for x in args.shard.split("/")))
    if args.merge:
        return merge()
    runs, market = backtest_and_record(loader.discover(config.STRATEGIES_DIR), config.LEDGER_DIR)
    market.factors = data.load_factors()
    rows = report.write_results(runs, market, config.RESULTS_DIR, config.LEDGER_DIR)
    report.print_summary(runs, rows)
    attempted = [r for r in runs if r.status != "not_replicable"]
    return 1 if attempted and not any(r.ok for r in attempted) else 0


if __name__ == "__main__":
    sys.exit(main())
