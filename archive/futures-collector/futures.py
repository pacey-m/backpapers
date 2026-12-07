"""ARCHIVED, ON HOLD (2026-12-06): free collector for futures prices from Yahoo Finance.

Not used by the engine, the pipeline or any workflow. See README.md in this folder.

Yahoo serves each contract month (``ESH27.CME``) while it trades and drops it after expiry
(HTTP 404), so a free futures history has to be collected as it happens:

* daily bars for every contract month in INSTRUMENTS: the first run stores each listed
  contract's history since listing, later runs add the finished sessions (and re-read the
  last 10 days so Yahoo's late corrections replace earlier values);
* 1-minute bars (Yahoo keeps only 30 days) for the two most active contracts of each market.

Layout (CSV, times in UTC; old files never change)::

    <out>/1d/<ROOT>/<CONTRACT>/<year>.csv      time = the session's trade date at 00:00 UTC
    <out>/1m/<ROOT>/<CONTRACT>/<YYYY-MM>.csv   time = the bar's start

Usage::

    python futures.py --out <folder> [--roots ES CL ...] [--no-minutes]
"""
from __future__ import annotations

import argparse
import json
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

import pandas as pd

YAHOO_CHART = "https://query2.finance.yahoo.com/v8/finance/chart/"
USER_AGENT = "backpapers-data/1.0"
HISTORY_FROM = "2000-01-01"   # first run: everything Yahoo has for a contract
REVISIT_DAYS = 10             # later runs re-read this many days so corrections replace old values
MINUTE_DAYS = 29              # Yahoo keeps 30 days of 1-minute bars, at most 7 days per request
MINUTE_CONTRACTS = 2          # 1-minute bars for this many most-active contracts per market
PAUSE_S = 0.3
CODES = "FGHJKMNQUVXZ"        # month codes, January..December
ALL = CODES

# root: (name, Yahoo exchange suffix, month cycle, contracts ahead to track)
INSTRUMENTS: dict[str, tuple[str, str, str, int]] = {
    # equity index
    "ES": ("E-mini S&P 500", "CME", "HMUZ", 4),
    "NQ": ("E-mini Nasdaq-100", "CME", "HMUZ", 4),
    "RTY": ("E-mini Russell 2000", "CME", "HMUZ", 4),
    "YM": ("E-mini Dow", "CBT", "HMUZ", 4),
    # US rates
    "ZT": ("2-year T-note", "CBT", "HMUZ", 3),
    "ZF": ("5-year T-note", "CBT", "HMUZ", 3),
    "ZN": ("10-year T-note", "CBT", "HMUZ", 3),
    "ZB": ("30-year T-bond", "CBT", "HMUZ", 3),
    "UB": ("Ultra T-bond", "CBT", "HMUZ", 3),
    "SR3": ("3-month SOFR", "CME", "HMUZ", 12),
    # energy
    "CL": ("WTI crude oil", "NYM", ALL, 24),
    "BZ": ("Brent crude oil", "NYM", ALL, 12),
    "NG": ("Henry Hub natural gas", "NYM", ALL, 24),
    "RB": ("RBOB gasoline", "NYM", ALL, 12),
    "HO": ("NY Harbor ULSD (heating oil)", "NYM", ALL, 12),
    # metals
    "GC": ("Gold", "CMX", "GJMQVZ", 6),
    "SI": ("Silver", "CMX", "HKNUZ", 5),
    "HG": ("Copper", "CMX", "HKNUZ", 5),
    "PL": ("Platinum", "NYM", "FJNV", 4),
    "PA": ("Palladium", "NYM", "HMUZ", 4),
    # grains and oilseeds
    "ZC": ("Corn", "CBT", "HKNUZ", 5),
    "ZS": ("Soybeans", "CBT", "FHKNQUX", 7),
    "ZW": ("Chicago SRW wheat", "CBT", "HKNUZ", 5),
    "KE": ("KC HRW wheat", "CBT", "HKNUZ", 5),
    "ZM": ("Soybean meal", "CBT", "FHKNQUVZ", 8),
    "ZL": ("Soybean oil", "CBT", "FHKNQUVZ", 8),
    # livestock
    "LE": ("Live cattle", "CME", "GJMQVZ", 6),
    "HE": ("Lean hogs", "CME", "GJKMNQVZ", 8),
    "GF": ("Feeder cattle", "CME", "FHJKQUVX", 8),
    # softs (ICE Futures US)
    "KC": ("Coffee C", "NYB", "HKNUZ", 5),
    "SB": ("Sugar No. 11", "NYB", "HKNV", 4),
    "CC": ("Cocoa", "NYB", "HKNUZ", 5),
    "CT": ("Cotton No. 2", "NYB", "HKNVZ", 5),
    # currencies (US dollars per unit, except as quoted by CME)
    "6E": ("Euro", "CME", "HMUZ", 3),
    "6J": ("Japanese yen", "CME", "HMUZ", 3),
    "6B": ("British pound", "CME", "HMUZ", 3),
    "6A": ("Australian dollar", "CME", "HMUZ", 3),
    "6C": ("Canadian dollar", "CME", "HMUZ", 3),
    "6S": ("Swiss franc", "CME", "HMUZ", 3),
    "6N": ("New Zealand dollar", "CME", "HMUZ", 3),
    "6M": ("Mexican peso", "CME", "HMUZ", 3),
}


# --------------------------------------------------------------------------- #
# contracts
# --------------------------------------------------------------------------- #
def contracts(root: str, today: pd.Timestamp) -> list[tuple[str, str]]:
    """(contract, Yahoo symbol) pairs to check: one month back, then ``ahead`` cycle months."""
    _, exch, cycle, ahead = INSTRUMENTS[root]
    y, m = (today.year, today.month - 1) if today.month > 1 else (today.year - 1, 12)
    out, upcoming = [], 0
    while upcoming < ahead:
        code = CODES[m - 1]
        if code in cycle:
            name = f"{root}{code}{y % 100:02d}"
            out.append((name, f"{name}.{exch}"))
            upcoming += (y, m) >= (today.year, today.month)
        y, m = (y, m + 1) if m < 12 else (y + 1, 1)
    return out


# --------------------------------------------------------------------------- #
# Yahoo
# --------------------------------------------------------------------------- #
def chart(symbol: str, interval: str, start: pd.Timestamp, end: pd.Timestamp,
          retries: int = 4) -> pd.DataFrame | None:
    """Bars from Yahoo's chart API, index = bar start (UTC). None if Yahoo has no such symbol.

    Always asks for explicit dates: ``range=max`` silently returns weekly bars.
    """
    params = {"interval": interval, "period1": int(start.timestamp()), "period2": int(end.timestamp())}
    url = YAHOO_CHART + urllib.parse.quote(symbol) + "?" + urllib.parse.urlencode(params)
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT, "Accept": "application/json"})
    last = ""
    for attempt in range(retries):
        try:
            with urllib.request.urlopen(req, timeout=60) as resp:
                data = json.loads(resp.read().decode("utf-8"))
            time.sleep(PAUSE_S)
            break
        except urllib.error.HTTPError as exc:
            if exc.code == 404:
                time.sleep(PAUSE_S)
                return None
            last = f"HTTP {exc.code} {exc.read().decode('utf-8', 'replace')[:200]}"
            if exc.code != 429 and exc.code < 500:
                raise RuntimeError(f"Yahoo {symbol} {interval}: {last}") from exc
        except (urllib.error.URLError, TimeoutError) as exc:
            last = str(exc)
        time.sleep(5 * (attempt + 1))
    else:
        raise RuntimeError(f"Yahoo {symbol} {interval} failed after {retries} tries: {last}")
    res = (data.get("chart") or {}).get("result") or [None]
    if not res[0]:
        return None
    res = res[0]
    gran = res.get("meta", {}).get("dataGranularity")
    if gran != interval:
        raise RuntimeError(f"Yahoo {symbol}: asked for {interval} bars, got {gran}")
    ts = res.get("timestamp") or []
    if not ts:
        return pd.DataFrame(columns=["open", "high", "low", "close", "volume"])
    q = res["indicators"]["quote"][0]
    df = pd.DataFrame({k: q.get(k) for k in ("open", "high", "low", "close", "volume")},
                      index=pd.to_datetime(ts, unit="s", utc=True)).astype(float)
    df = df.dropna(how="all", subset=["open", "high", "low", "close"])
    return df[~df.index.duplicated(keep="last")].sort_index()


# --------------------------------------------------------------------------- #
# storage: CSV partitioned by year or month
# --------------------------------------------------------------------------- #
def _read(path: Path) -> pd.DataFrame:
    df = pd.read_csv(path, index_col="time")
    df.index = pd.to_datetime(df.index, utc=True)
    return df


def append(folder: Path, df: pd.DataFrame, by: str, keep: str = "first") -> int:
    """Merge ``df`` into ``folder``'s CSV files; ``keep="last"`` lets new values replace old ones."""
    if df.empty:
        return 0
    folder.mkdir(parents=True, exist_ok=True)
    added = 0
    for period, part in df.sort_index().groupby([f"{t:%Y}" if by == "year" else f"{t:%Y-%m}" for t in df.index]):
        path = folder / f"{period}.csv"
        old = _read(path) if path.exists() else part.iloc[:0]
        merged = pd.concat([old, part])
        merged = merged[~merged.index.duplicated(keep=keep)].sort_index()
        added += len(merged) - len(old)
        out = merged.copy()
        out.index = out.index.strftime("%Y-%m-%dT%H:%M:%SZ")
        out.to_csv(path, index_label="time", lineterminator="\n")
    return added


def last_time(folder: Path) -> pd.Timestamp | None:
    files = sorted(folder.glob("*.csv")) if folder.exists() else []
    for path in reversed(files):
        df = _read(path)
        if len(df):
            return df.index.max()
    return None


# --------------------------------------------------------------------------- #
# collection
# --------------------------------------------------------------------------- #
def update_daily(out: Path, root: str, contract: str, symbol: str, now: pd.Timestamp) -> tuple[int, float] | None:
    """Store finished daily sessions. Returns (rows added, last session's volume), None if not on Yahoo."""
    folder = out / "1d" / root / contract
    last = last_time(folder)
    start = pd.Timestamp(HISTORY_FROM, tz="UTC") if last is None else last - pd.Timedelta(days=REVISIT_DAYS)
    df = chart(symbol, "1d", start, now)
    if df is None:
        return None
    # Yahoo stamps a session at midnight New York time of its trade date (the session opens at
    # 18:00 the evening before). It is finished once the next session opened, at 18:00 on that date.
    trade_date = df.index.tz_convert("America/New_York").normalize().tz_localize(None)
    finished = trade_date + pd.Timedelta(hours=18) <= now.tz_convert("America/New_York").tz_localize(None)
    df = df[finished]
    df.index = pd.DatetimeIndex(trade_date[finished]).tz_localize("UTC")
    added = append(folder, df, "year", keep="last")
    return added, float(df["volume"].iloc[-1]) if len(df) and pd.notna(df["volume"].iloc[-1]) else 0.0


def update_minutes(out: Path, root: str, contract: str, symbol: str, now: pd.Timestamp) -> int:
    """Store finished 1-minute bars since the last stored one (at most MINUTE_DAYS back)."""
    folder = out / "1m" / root / contract
    cutoff = now.floor("min") - pd.Timedelta(minutes=1)          # the current minute is still open
    earliest = now - pd.Timedelta(days=MINUTE_DAYS)
    last = last_time(folder)
    t = max(last + pd.Timedelta(minutes=1), earliest) if last is not None else earliest
    frames = []
    while t <= cutoff:
        stop = min(t + pd.Timedelta(days=7), cutoff + pd.Timedelta(minutes=1))
        df = chart(symbol, "1m", t, stop)
        if df is None:
            break
        frames.append(df)
        t = stop
    if not frames:
        return 0
    df = pd.concat(frames)
    df = df[~df.index.duplicated(keep="last")]
    return append(folder, df[df.index <= cutoff], "month")


def update_all(out: Path, roots: list[str] | None = None, minutes: bool = True, log=print) -> int:
    """Collect every market in ``roots`` (default: all of INSTRUMENTS). Returns the number of errors."""
    now = pd.Timestamp.now(tz="UTC")
    errors = 0
    for root in roots or list(INSTRUMENTS):
        rows, active, listed = 0, [], []
        for contract, symbol in contracts(root, now):
            try:
                got = update_daily(out, root, contract, symbol, now)
            except Exception as exc:   # one bad symbol must not stop the rest
                errors += 1
                log(f"  {symbol} daily: {exc}")
                continue
            if got is None:
                continue
            listed.append(contract)
            rows += got[0]
            last = last_time(out / "1d" / root / contract)
            if last is not None and now - last <= pd.Timedelta(days=7):
                active.append((got[1], contract, symbol))
        bars = 0
        top = [c for c in sorted(active, reverse=True)[:MINUTE_CONTRACTS]] if minutes else []
        for _, contract, symbol in top:
            try:
                bars += update_minutes(out, root, contract, symbol, now)
            except Exception as exc:
                errors += 1
                log(f"  {symbol} 1m: {exc}")
        log(f"{root}: {len(listed)} contracts ({', '.join(listed)}), +{rows} daily rows"
            + (f"; 1m {', '.join(c for _, c, _ in top)}: +{bars} bars" if minutes else ""))
    return errors


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Archived: collect futures prices from Yahoo Finance")
    ap.add_argument("--out", required=True, help="folder to store the CSV files in (never a public repo)")
    ap.add_argument("--roots", nargs="*", help=f"markets (default all: {' '.join(INSTRUMENTS)})")
    ap.add_argument("--no-minutes", action="store_true", help="daily bars only")
    args = ap.parse_args(argv)
    errors = update_all(Path(args.out), args.roots, not args.no_minutes)
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
