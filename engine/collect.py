"""The daily data collection: brings the private data vault up to date, so that backtests only read.

    python -m engine.collect                      # everything the library uses
    python -m engine.collect --only minutes       # one part: daily, forex, factors, universe, accounts, spreads, minutes
    python -m engine.collect --if-due             # nothing if every market is complete (scheduled runs)
    python -m engine.collect --workers 4          # more Alpaca requests at once (a first big download)

Run by the ``collect`` workflow of backpapers-data, which then commits what changed. It reads
strategies/*/meta.json, the live ledger and the papers waiting for minute data to know which series
are needed, downloads what is missing (engine/download.py) and writes ``status.json``: for each
calendar the last session the vault is complete for, where every backtest ends, and when the company
accounts were last brought up to date (engine/health.py watches both).

A ticker that cannot be updated only costs a warning: the strategies using it wait at its last
close. The run fails (and GitHub emails the owner) only when a whole market stands still.
"""
from __future__ import annotations

import argparse
import json
import logging
import sys
import time
from pathlib import Path

import pandas as pd

from engine import calendar as cal
from engine import accounts, config, download, ledger, library, loader, store
from engine import universe as uni
from engine.intraday import GROUPS

PARTS = ("daily", "forex", "factors", "universe", "accounts", "spreads", "minutes")
#: Sessions a market may stand still before the run fails.
MAX_LAG = {cal.NYSE: 2, cal.CRYPTO: 3, cal.FOREX: 5}
#: More companies than this without an answer (of about 500): the accounts were not brought up to date.
MAX_ACCOUNT_PROBLEMS = 25
#: The ticker that decides whether a session's prices are out, and the share of the others that must have one.
KEY_TICKER = {cal.NYSE: "SPY", cal.CRYPTO: "BTC-USD"}
MOST = 0.9
#: What the paper pipeline did with every paper (read for the minute data papers wait for).
RUNS = config.ROOT / "pipeline" / "queue" / "runs.jsonl"


def requested(runs: Path = RUNS) -> set[str]:
    """Tickers whose minute history a paper is waiting for: the ``needs`` of each "deferred" paper in
    the pipeline's runs.jsonl (pipeline/process.py: waiting)."""
    last: dict[str, dict] = {}
    for line in runs.read_text(encoding="utf-8").splitlines() if runs.exists() else []:
        if line.strip():
            rec = json.loads(line)
            if rec.get("outcome") != "error":
                last[rec["key"]] = rec
    return {t for r in last.values() if r.get("outcome") == "deferred" for t in r.get("needs") or []}


def needs(entries: list[loader.StrategyEntry] | None = None, ledger_dir: Path = config.LEDGER_DIR,
          runs: Path = RUNS) -> dict[str, set[str]]:
    """What the library reads: tickers per calendar, index names under "index", and under "minutes"
    the instruments of intraday strategies and of papers waiting for them."""
    entries = loader.discover() if entries is None else entries
    index_ids = {e.id for e in entries if e.meta and any(uni.is_universe(t) for t in e.meta.get("instruments") or [])}
    intraday_ids = {e.id for e in entries if e.meta and e.meta.get("rebalance") == "I"}
    # Also what the ledger still holds, so a ticker dropped from a strategy can be sold at a real price.
    tickers = set(library.required_tickers(entries)) | set(ledger.held_tickers(ledger_dir, exclude=index_ids))
    names, plain = uni.split_universe(tickers)
    out: dict[str, set[str]] = {n: {t for t in plain if cal.calendar_of_ticker(t) == n} for n in config.CALENDARS}
    out[cal.NYSE] |= {KEY_TICKER[cal.NYSE]}
    out[cal.CRYPTO] |= {KEY_TICKER[cal.CRYPTO]}
    out["index"] = set(names)
    out["minutes"] = (set(library.required_intraday_tickers(entries))
                      | set(ledger.held_tickers(ledger_dir, ids=intraday_ids))
                      | requested(runs))
    for t in out["minutes"]:
        out[cal.calendar_of_ticker(t)].add(t)
    return out


def index_stocks(root: Path, names: set[str]) -> set[str]:
    """Every stock of the indices ``names`` with stored prices."""
    return {p.stem for n in names for p in (root / "daily" / uni.GROUPS[n]).glob("*.csv")}


def complete_through(root: Path, calendar: str, tickers: set[str], end: pd.Timestamp) -> pd.Timestamp | None:
    """The last session with a stored close for the calendar's key ticker and nearly all live tickers."""
    lasts = {t: rows.index[-1] for t in tickers if (rows := store.read_daily(root, calendar, t)) is not None and len(rows)}
    sessions = cal.sessions(end - pd.Timedelta(days=40), end, calendar)
    live = [d for d in lasts.values() if d >= sessions[-min(len(sessions), config.LATE_SESSIONS + 1)]]
    key = lasts.get(KEY_TICKER[calendar])
    for day in sessions[::-1]:
        if key is not None and key >= day and sum(d >= day for d in live) >= MOST * len(live):
            return day
    return key


def write_status(root: Path, need: dict[str, set[str]], now_utc: pd.Timestamp | None = None,
                 accounts_ok: bool = False) -> dict[str, int]:
    """Write status.json; returns how many sessions each market is behind the clock. ``accounts_ok``: the
    company accounts were brought up to date just now (else their last time stays)."""
    from engine import forex as fx

    through, behind = {}, {}
    for name in (cal.NYSE, cal.CRYPTO, cal.FOREX):
        end = cal.last_completed_session(now_utc, name)
        if name == cal.FOREX:
            path = root / fx.ECB_FILE
            day = min(end, store.read_csv(path).index[-1]) if path.exists() else None
        else:
            day = complete_through(root, name, need[name], end)
        if day is not None:
            through[name] = f"{day:%Y-%m-%d}"
        behind[name] = len(cal.sessions(day, end, name)) - 1 if day is not None else 999
    updated = time.strftime("%Y-%m-%dT%H:%MZ", time.gmtime())
    checked = updated if accounts_ok else store.read_json(root / "status.json").get("accounts")
    store.write_json(root / "status.json", {"updated": updated, "through": through} | ({"accounts": checked} if checked else {}))
    return behind


def is_due(root: Path, now_utc: pd.Timestamp | None = None, minutes: set[str] = frozenset()) -> bool:
    """Has any market closed a session that the vault is not complete for yet, or is the history of
    one of the ``minutes`` tickers still missing?"""
    through = store.read_json(root / "status.json").get("through", {})
    ends = {n: cal.last_completed_session(now_utc, n) for n in GROUPS}
    return (any(through.get(n) != f"{end:%Y-%m-%d}" for n, end in ends.items())
            or any(not store.has_minutes(root, GROUPS[n], t, ends[n]) for t in minutes
                   if (n := cal.calendar_of_ticker(t)) in GROUPS))


def collect(root: Path, parts: tuple[str, ...] = PARTS, workers: int = 1, need: dict[str, set[str]] | None = None) -> int:
    """Update the vault's data folder ``root``. Returns the exit code."""
    need = need or needs()
    ends = {n: cal.last_completed_session(None, n) for n in (cal.NYSE, cal.CRYPTO, cal.FOREX)}
    minute = {n: {t for t in need["minutes"] if t in need[n]} for n in ends}
    jobs = {
        "daily": [(f"{len(need[n])} {n} tickers", lambda n=n: download.daily(root, n, sorted(need[n]), ends[n]))
                  for n in (cal.NYSE, cal.CRYPTO)],
        "forex": [("forex rates", lambda: download.forex(root, ends[cal.FOREX]))],
        "factors": [("Fama-French factors", lambda: download.factors(root))],
        "universe": [(name, lambda name=name: download.universe(root, name, ends[cal.NYSE])) for name in sorted({uni.source_name(n) for n in need["index"]})],
        "accounts": [("company accounts", lambda: accounts.collect(root, "SP500", ends[cal.NYSE]))],
        "spreads": [("bid-ask spreads", lambda: download.spreads(root, sorted(need[cal.NYSE] | index_stocks(root, need["index"]))))],
        "minutes": [(f"minute bars of {len(minute[n])} {n} tickers",
                     lambda n=n, g=g: download.minutes(root, g, sorted(minute[n]), ends[n], by_day=True, workers=workers))
                    for n, g in GROUPS.items()],
    }
    accounts_ok = False
    for part in parts:
        for label, job in jobs[part]:
            t0 = time.monotonic()
            try:
                problems = job()
            except Exception as exc:          # one source down never stops the others
                logging.getLogger(__name__).exception("%s", label)
                problems = [f"{type(exc).__name__}: {exc}"]
            if part == "accounts":
                accounts_ok = len(problems) <= MAX_ACCOUNT_PROBLEMS
            print(f"{label}: {time.monotonic() - t0:.0f} s, {len(problems)} problem(s)", flush=True)
            for p in problems:
                print(f"::warning::{label}: {p}" if len(problems) <= 20 else f"  {p}")
    if "minutes" in parts:
        for group in GROUPS.values():
            store.close_months(root, group, min(ends.values()))
    behind = write_status(root, need, accounts_ok=accounts_ok)
    print(f"complete through: {store.read_json(root / 'status.json')['through']}")
    stuck = [n for n, k in behind.items() if k > MAX_LAG[n]]
    for n in stuck:
        print(f"::error::{n}: no new prices for {behind[n]} sessions")
    return 1 if stuck else 0


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="python -m engine.collect", description=__doc__.splitlines()[0])
    ap.add_argument("--vault", type=Path, default=config.VAULT_DIR, help="the backpapers-data folder")
    ap.add_argument("--only", default=",".join(PARTS), help=f"comma-separated parts of {', '.join(PARTS)}")
    ap.add_argument("--workers", type=int, default=1, help="downloads at once for missing minute history")
    ap.add_argument("--if-due", action="store_true", help="do nothing if every market is complete already")
    args = ap.parse_args(argv)
    if args.if_due and not is_due(args.vault / "data", minutes=needs()["minutes"]):
        print("every market is complete through its last session: nothing to do")
        return 0
    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(name)s: %(message)s")
    logging.getLogger("yfinance").setLevel(logging.CRITICAL)
    return collect(args.vault / "data", tuple(p for p in args.only.split(",") if p), args.workers)


if __name__ == "__main__":
    sys.exit(main())
