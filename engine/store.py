"""Where market data lives on disk: one set of files, in two folders.

* **The data vault** (config.VAULT_DIR, the private repo backpapers-data): every series the
  library uses, brought up to date once a day by engine/collect.py. Backtests only read it.
* **The local folder** (config.CACHE_DIR, gitignored): the same files for what the vault does
  not have yet, i.e. a ticker a strategy has just introduced. The loaders download it there; the
  next collect run puts it in the vault.

So backtests make no API calls for anything the vault knows, whatever the size of the library.

Files
-----
::

    status.json                                 {"updated": ..., "through": {"nyse": "2026-12-23", ...}}
    daily/<group>/<TICKER>.csv                  date,close,index     group: nyse, crypto, sp500
    minute/<group>/<TICKER>/<YYYY-MM>.parquet   1-minute bars        group: stocks, crypto, forex
    minute/<group>/days/<YYYY-MM-DD>.parquet    the running month: one file a day, all tickers
    minute/<group>/state.json                   {"<TICKER>": "<last day stored>"}
    minute/stocks/<TICKER>/daily.csv            date,close,index,split   turns raw bars into adjusted ones
    spreads.csv                                 ticker,half_spread_bps,samples   stocks and ETFs, measured once
    forex/, factors/, universe/                 small source files (engine/forex.py, data.py, universe.py)
    futures/                                    CME data, written by the vault's own code (engine/futures.py)

Rows are written once
---------------------
A dividend or split rescales every adjusted close before it, and Yahoo's adjusted closes differ
in the 7th digit from one download to the next. Storing those would rewrite the whole history
daily and make every backtest look out of date. So a daily file keeps ``close`` (the price as it
traded) and ``index``, a total-return index chained forward: a new day only adds a row, and a
stored row changes only when the source really corrected it (:func:`chain`). Adjusted prices are
``index`` scaled so that the last one is the real last price (:func:`adjusted`), which is exactly
what back-adjusted closes are.
"""
from __future__ import annotations

import json
import logging
from functools import lru_cache
from pathlib import Path

import numpy as np
import pandas as pd

from engine import config

log = logging.getLogger(__name__)

FIELDS = ["open", "high", "low", "close", "volume"]
#: Two downloads of the same daily return may differ by this much (Yahoo's single-precision noise, about
#: 1e-6, on top of rounding left in the first stored rows, up to 1e-5). At 1e-5 the noise tipped one S&P 500
#: stock after another over the line, and each time every strategy on the index was rerun (2026-12-26). Real
#: corrections are far larger: of 948 tickers none differed by between 1e-5 and 5e-5.
SAME_RETURN = 2e-5
#: A one-day move this large, up or down, waits before it is believed (see chain()).
SUSPICIOUS_MOVE = 0.45
SUSPICIOUS_DAYS = 3


# --------------------------------------------------------------------------- #
# the two folders
# --------------------------------------------------------------------------- #
def vault() -> Path | None:
    """The vault's data folder if it is on this machine (it has a status.json), else None."""
    root = Path(config.VAULT_DIR) / "data"
    return root if (root / "status.json").exists() else None


def local() -> Path:
    """The local folder for series the vault does not have."""
    return Path(config.CACHE_DIR)


def through(calendar: str) -> pd.Timestamp | None:
    """The last session the vault is complete for on ``calendar`` (None without a vault)."""
    root = vault()
    if root is None:
        return None
    day = read_json(root / "status.json").get("through", {}).get(calendar)
    return pd.Timestamp(day) if day else None


def safe(ticker: str) -> str:
    """A ticker as a file name ("^VIX" -> "_VIX"; Windows refuses files called CON or AUX)."""
    name = "".join(c if c.isalnum() or c in "-_.=" else "_" for c in ticker)
    return f"{name}_" if name.upper() in ("CON", "PRN", "AUX", "NUL") else name


def read_json(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}


def write_text(path: Path, text: str) -> None:
    """Write ``text`` with LF endings, replacing the file in one step (never half a file)."""
    path.parent.mkdir(parents=True, exist_ok=True)
    part = path.with_name(path.name + ".part")
    with open(part, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(text)
    part.replace(path)


def write_json(path: Path, obj: dict) -> None:
    write_text(path, json.dumps(obj, indent=1, sort_keys=True) + "\n")


def read_csv(path: Path) -> pd.DataFrame:
    """A CSV whose first column is a date, indexed by it."""
    df = pd.read_csv(path)
    df.index = pd.DatetimeIndex(pd.to_datetime(df.pop(df.columns[0]))).astype("datetime64[ns]")
    df.index.name = None
    return df


def write_csv(path: Path, df: pd.DataFrame) -> None:
    write_text(path, df.to_csv(index_label="date", date_format="%Y-%m-%d", float_format="%.10g", lineterminator="\n"))


# --------------------------------------------------------------------------- #
# daily series
# --------------------------------------------------------------------------- #
def daily_path(root: Path, group: str, ticker: str) -> Path:
    return root / "daily" / group / f"{safe(ticker)}.csv"


def read_daily(root: Path | None, group: str, ticker: str) -> pd.DataFrame | None:
    """The stored ``close`` / ``index`` rows of a ticker (None if this folder does not have it)."""
    path = daily_path(root, group, ticker) if root is not None else None
    return read_csv(path) if path is not None and path.exists() else None


def read_spreads(root: Path | None) -> dict[str, float]:
    """{ticker: half its bid-ask spread in bps} (NaN: looked for, no quotes found)."""
    path = root / "spreads.csv" if root is not None else None
    if path is None or not path.exists():
        return {}
    df = pd.read_csv(path, keep_default_na=False, na_values={"half_spread_bps": [""]})     # "NA" is a ticker
    return dict(zip(df["ticker"], df["half_spread_bps"].astype(float)))


def add_spreads(root: Path, found: dict[str, tuple[float, int]]) -> None:
    """Add {ticker: (half spread in bps, number of samples)}; a ticker already stored keeps its value."""
    path = root / "spreads.csv"
    rows = path.read_text(encoding="utf-8").splitlines()[1:] if path.exists() else []
    have = {r.split(",")[0] for r in rows}
    rows += [f"{t},{'' if v != v else format(v, '.4g')},{n}" for t, (v, n) in found.items() if t not in have]
    write_text(path, "\n".join(["ticker,half_spread_bps,samples", *sorted(rows)]) + "\n")


def adjusted(frame: pd.DataFrame) -> pd.Series:
    """Adjusted closes from stored rows: ``index`` scaled so that the last price is the real one."""
    return frame["index"] * scale(frame)


def scale(frame: pd.DataFrame) -> float:
    """The factor :func:`adjusted` applies (1 for a series that is not a price, see chain())."""
    if not len(frame) or frame["index"].iloc[-1] == frame["close"].iloc[-1] or (frame["index"] <= 0).any():
        return 1.0
    return float(frame["close"].iloc[-1] / frame["index"].iloc[-1])


def chain(old: pd.Series | None, fresh: pd.Series, tick: float = 0.0) -> tuple[pd.Series, pd.Timestamp | None]:
    """``old`` (a stored index) carried on with ``fresh`` (the same series downloaded now).

    Both are positive levels known up to a constant factor. Stored rows stay exactly as they
    are and new days are chained onto the last common one, so a rescaled history (a dividend)
    changes nothing. From the first day on which the two really disagree (a corrected price, a
    dividend posted late, a day that was missing), ``fresh`` replaces the stored rows. Returns
    (the new index, that first day or None).

    ``tick`` is the rounding step of the source's prices (Alpaca: cents), which widens what
    counts as "the same". A series with zero or negative values (a yield, a spread) cannot be
    chained and is compared and stored as it is.
    """
    fresh = fresh.dropna()
    if old is None or not len(old):
        return fresh, None
    if not len(fresh):
        return old, None
    if (fresh <= 0).any() or (old <= 0).any():
        both = old.index.intersection(fresh.index)
        bad = both[(old[both] - fresh[both]).abs() > SAME_RETURN * old[both].abs().clip(lower=1.0)]
        first = _first(bad, fresh.index[(fresh.index > old.index[0]) & (fresh.index <= old.index[-1])
                                        & ~fresh.index.isin(old.index)])
        keep = old if first is None else old[old.index < first]
        return pd.concat([keep, fresh[fresh.index > keep.index[-1]]]) if len(keep) else fresh, first
    both = old.index.intersection(fresh.index)
    if not len(both):
        return old, None                       # nothing in common: it cannot be chained
    ratio = fresh[both] / old[both]
    step = (ratio / ratio.shift() - 1.0).abs().iloc[1:]
    bad = step.index[(step > SAME_RETURN + 2.0 * tick / fresh[step.index]).to_numpy()]
    inside = fresh.index[(fresh.index > both[0]) & (fresh.index <= old.index[-1])]
    first = _first(bad, inside[~inside.isin(old.index)])
    keep = old if first is None else old[old.index < first]
    if not len(keep.index.intersection(both)):
        return old, None
    base = keep.index.intersection(both)[-1]
    new = fresh[fresh.index > (keep.index[-1] if first is None else base)] / ratio[base]
    return pd.concat([keep, new]), first


def _first(*groups: pd.Index) -> pd.Timestamp | None:
    days = [g[0] for g in groups if len(g)]
    return min(days) if days else None


def merge_daily(old: pd.DataFrame | None, close: pd.Series, adj: pd.Series, end: pd.Timestamp,
                tick: float = 0.0, splits: bool = True) -> tuple[pd.DataFrame, str | None]:
    """Stored rows ``old`` brought up to ``end`` with a new download. Returns (rows, note or None).

    ``close`` are prices as traded, ``adj`` the source's adjusted closes. Refused, so the stored
    rows stay as they are: a download with much less history than is stored, and a one-day move
    of more than SUSPICIOUS_MOVE (usually a split the source has not applied to its history yet)
    until it is SUSPICIOUS_DAYS old. A strategy using the ticker simply waits for it. ``splits``
    False: the series has no splits (an index, a coin), so any move is believed at once.
    """
    adj = adj.dropna()
    adj = adj[adj.index <= end]
    close = close.reindex(adj.index)
    close = close.where(close.notna(), adj)
    if not len(adj):
        return (old if old is not None else pd.DataFrame({"close": [], "index": []}, index=pd.DatetimeIndex([]))), None
    if old is None or not len(old):
        return pd.DataFrame({"close": close, "index": adj}), None
    span = adj.index >= old.index[0]
    if adj.index[0] <= old.index[0] and span.sum() < 0.9 * len(old):
        return old, f"kept the stored rows: the download has only {int(span.sum())} of {len(old)}"
    index, first = chain(old["index"], adj, tick)
    note = None
    changed = index[index.index >= first] if first is not None else index[index.index > old.index[-1]]
    if splits and len(changed) and (index > 0).all():
        move = index.pct_change().reindex(changed.index).abs()
        wild = move.index[(move > SUSPICIOUS_MOVE).to_numpy()]
        known = old["index"].pct_change().abs()
        wild = [d for d in wild if not known.get(d, 0.0) > SUSPICIOUS_MOVE]
        if wild and len(adj.index[adj.index > wild[0]]) < SUSPICIOUS_DAYS:
            note = f"{wild[0]:%Y-%m-%d} moved {index.pct_change()[wild[0]]:+.0%}: waiting to see if it is real"
            index = index[index.index < wild[0]]
            if first is not None and wild[0] <= old.index[-1]:
                return old, note
    if first is not None and note is None:
        was, now = old["index"].pct_change().get(first, np.nan), index.pct_change().get(first, np.nan)
        note = f"corrected from {first:%Y-%m-%d} (that day {was:+.3%} -> {now:+.3%})"
    out = pd.DataFrame({"close": close.reindex(index.index), "index": index})
    keep = old.index if first is None else old.index[old.index < first]
    out.loc[keep, "close"] = old.loc[keep, "close"]
    return out, note


# --------------------------------------------------------------------------- #
# 1-minute bars
# --------------------------------------------------------------------------- #
def _pack(x: np.ndarray, limit: int = 8) -> tuple[np.ndarray, int | None]:
    """``x`` as whole numbers of 10^-d for the smallest d that is exact, or unchanged (d = None)."""
    for d in range(limit + 1):
        q = np.rint(x * 10.0 ** d)
        if (np.abs(q) < 2 ** 53).all() and (q / 10.0 ** d == x).all():
            return q.astype("int64"), d
    return x, None


def write_bars(path: Path, bars: pd.DataFrame) -> None:
    """Minute bars (index = bar END time; optionally a ``ticker`` column) as a compact, exact parquet file.

    Prices are whole numbers of the smallest step they need, each stored relative to its
    neighbours (about 70 KB a month for SPY instead of 240), and read back bit for bit.
    """
    import pyarrow as pa
    import pyarrow.parquet as pq

    cols: dict[str, np.ndarray] = {"time": bars.index.to_numpy("datetime64[m]").astype("int64")}
    px, d = _pack(bars[FIELDS[:4]].to_numpy(float))
    o, h, l, c = px.T
    if d is not None:
        prev = np.concatenate([[0], c[:-1]]) if len(c) else c
        o, h, l = o - prev, h - np.maximum(o, c), np.minimum(o, c) - l
    vol, dv = _pack(bars["volume"].to_numpy(float))
    cols |= {"open": o, "high": h, "low": l, "close": c, "volume": vol}
    table = pa.table(cols)
    if "ticker" in bars.columns:
        table = table.append_column("ticker", pa.array(bars["ticker"].astype(str)))
    meta = {"price_decimals": "" if d is None else str(d), "volume_decimals": "" if dv is None else str(dv)}
    ints = {k: "DELTA_BINARY_PACKED" for k, v in cols.items() if v.dtype.kind == "i"}
    path.parent.mkdir(parents=True, exist_ok=True)
    part = path.with_name(path.name + ".part")
    pq.write_table(table.replace_schema_metadata(meta), part, compression="zstd", compression_level=9,
                   use_dictionary=["ticker"] if "ticker" in bars.columns else False, column_encoding=ints)
    part.replace(path)


def read_bars(path: Path) -> pd.DataFrame:
    """The bars :func:`write_bars` stored: index = bar END time, float columns, ``ticker`` if stored."""
    import pyarrow.parquet as pq

    table = pq.read_table(path)
    meta = {k.decode(): v.decode() for k, v in (table.schema.metadata or {}).items()}
    raw = {n: table[n].to_numpy() for n in table.column_names}
    o, h, l, c = raw["open"], raw["high"], raw["low"], raw["close"]
    if meta["price_decimals"]:
        prev = np.concatenate([[0], c[:-1]]) if len(c) else c
        o = o + prev
        h, l = h + np.maximum(o, c), np.minimum(o, c) - l
        o, h, l, c = (x / 10.0 ** int(meta["price_decimals"]) for x in (o, h, l, c))
    v = raw["volume"] / 10.0 ** int(meta["volume_decimals"]) if meta["volume_decimals"] else raw["volume"]
    out = pd.DataFrame({"open": o, "high": h, "low": l, "close": c, "volume": v}, dtype=float,
                       index=pd.DatetimeIndex(raw["time"].astype("datetime64[m]").astype("datetime64[ns]"), name="time"))
    if "ticker" in raw:
        out["ticker"] = raw["ticker"]
    return out


def no_bars() -> pd.DataFrame:
    return pd.DataFrame(columns=FIELDS, index=pd.DatetimeIndex([], name="time"), dtype=float)


def minute_dir(root: Path, group: str) -> Path:
    return root / "minute" / group


def factors_path(root: Path, ticker: str) -> Path:
    return minute_dir(root, "stocks") / safe(ticker) / "daily.csv"


def read_daily_factors(root: Path, ticker: str) -> pd.DataFrame | None:
    """Daily ``close`` (as traded), ``index`` and ``split`` (chained like a daily file) of a stock with minute bars."""
    path = factors_path(root, ticker)
    return read_csv(path) if path.exists() else None


def minute_state(root: Path | None, group: str) -> dict[str, pd.Timestamp]:
    """{ticker: last day stored} for the minute bars in ``root``."""
    return ({t: pd.Timestamp(d) for t, d in read_json(minute_dir(root, group) / "state.json").items()}
            if root is not None else {})


def has_minutes(root: Path | None, group: str, ticker: str, end: pd.Timestamp) -> bool:
    """True if ``root`` holds the minute bars of ``ticker`` up to about ``end``: not while their
    history is still being filled in, not in a clone that leaves the big files out, and for a stock
    not without the daily closes that adjust them."""
    day = minute_state(root, group).get(ticker)
    return (day is not None and day >= pd.Timestamp(end) - pd.Timedelta(days=15)
            and any((minute_dir(root, group) / safe(ticker)).glob("*.parquet"))
            and (group != "stocks" or factors_path(root, ticker).exists()))


def forget_minutes(root: Path, group: str, ticker: str) -> None:
    """Drop ``ticker`` from the state (it turned out to have no minute data)."""
    state = read_json(minute_dir(root, group) / "state.json")
    state.pop(ticker, None)
    write_json(minute_dir(root, group) / "state.json", state)


def _start_day(bars: pd.DataFrame) -> pd.DatetimeIndex:
    """The calendar day each bar STARTS on: the file it belongs to."""
    return (bars.index - pd.Timedelta(minutes=1)).normalize()


def _union(parts: list[pd.DataFrame]) -> pd.DataFrame:
    parts = [p for p in parts if len(p)]
    if not parts:
        return no_bars()
    df = pd.concat(parts) if len(parts) > 1 else parts[0]
    if "ticker" not in df.columns:
        return df[~df.index.duplicated(keep="last")].sort_index()
    df = df.sort_index(kind="stable").sort_values("ticker", kind="stable")     # by ticker, then time
    return df[~pd.MultiIndex.from_arrays([df["ticker"], df.index]).duplicated(keep="last")]


def add_minutes(root: Path, group: str, bars: dict[str, pd.DataFrame], through: pd.Timestamp,
                by_day: bool) -> None:
    """Add new minute bars and note that every ticker in ``bars`` is complete through ``through``.

    ``by_day`` False (filling in history): straight into each ticker's month files. True (the
    daily update): into one file per day for all tickers, so a day adds one small file instead
    of rewriting a month file per ticker; :func:`close_months` later turns them into month files.
    """
    base = minute_dir(root, group)
    if by_day:
        frames = [b.assign(ticker=t) for t, b in sorted(bars.items()) if len(b)]
        if frames:
            new = pd.concat(frames)
            for day, part in new.groupby(_start_day(new)):
                path = base / "days" / f"{day:%Y-%m-%d}.parquet"
                write_bars(path, _union(([read_bars(path)] if path.exists() else []) + [part]))
    else:
        for t, b in bars.items():
            (base / safe(t)).mkdir(parents=True, exist_ok=True)
            for month, part in b.groupby(_start_day(b).to_period("M")):
                path = base / safe(t) / f"{month}.parquet"
                write_bars(path, _union(([read_bars(path)] if path.exists() else []) + [part]))
    state = {t: f"{d:%Y-%m-%d}" for t, d in minute_state(root, group).items()}
    state |= {t: f"{pd.Timestamp(through):%Y-%m-%d}" for t in bars}
    write_json(base / "state.json", state)
    _day_bars.cache_clear()


def close_months(root: Path, group: str, today: pd.Timestamp) -> int:
    """Turn the day files of finished months into per-ticker month files. Returns days filed away."""
    base, done = minute_dir(root, group), 0
    days = sorted((base / "days").glob("*.parquet"))
    months = sorted({p.stem[:7] for p in days if p.stem[:7] < f"{pd.Timestamp(today):%Y-%m}"})
    for month in months:
        files = [p for p in days if p.stem[:7] == month]
        for t, part in pd.concat([read_bars(p) for p in files]).groupby("ticker"):
            path = base / safe(t) / f"{month}.parquet"
            write_bars(path, _union(([read_bars(path)] if path.exists() else []) + [part[FIELDS]]))
        for p in files:
            p.unlink()
        done += len(files)
    _day_bars.cache_clear()
    return done


@lru_cache(maxsize=4)
def _day_bars(base: Path) -> dict[str, pd.DataFrame]:
    """The running month's day files, split by ticker (read once per process)."""
    files = sorted((base / "days").glob("*.parquet"))
    if not files:
        return {}
    return {t: part[FIELDS] for t, part in pd.concat([read_bars(p) for p in files]).groupby("ticker")}


def read_minutes(root: Path, group: str, ticker: str) -> pd.DataFrame:
    """Every stored minute bar of ``ticker`` in ``root``, sorted by END time."""
    base = minute_dir(root, group)
    parts = [read_bars(p) for p in sorted((base / safe(ticker)).glob("*.parquet"))]
    recent = _day_bars(base).get(ticker)
    return _union(parts + ([recent] if recent is not None else []))
