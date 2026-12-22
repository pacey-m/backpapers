"""Index universes without survivorship bias: point-in-time S&P 500 members and their prices.

A daily strategy may list an index name from config.UNIVERSES (``"SP500"``) in its
universe. On each decision date it then sees the stocks that were in the index on
that date, including the ones later removed, merged away or bankrupt, so its
backtest does not only pick from today's survivors.

Membership (free, refreshed daily)
----------------------------------
1. The hand-checked daily membership history 1996 onward (config.UNIVERSES "history_url",
   MIT licence): rows ``date, "T1,T2,..."``, each the members from that date on, with
   tickers as they were on that date (FB until 2022, META after).
2. Changes after its last row, from the table of dated changes in Wikipedia's
   "Historical components of the S&P 500" ("Effective Date", added and removed ticker).
3. Today's list from Wikipedia's "List of S&P 500 companies". Whatever 1 and 2 do not
   explain (a ticker change, a change missing from the table) is applied on the first
   session after the history's last row. The list is edited by hand and lags the dated
   changes by days, so a change at most config.UNIVERSE_LIST_LAG_DAYS old wins over it,
   and a change dated after the last session is not applied early. A dated change the
   list still contradicts after that is overruled by the list from the session after the
   last dated change: every date is fixed, so a new day never rewrites earlier rows (that
   would rerun every S&P 500 backtest from 2018, see report.MarketHasher.prefix).

``members`` is a boolean frame (sessions x tickers): True when the ticker was in the
index on that session (changes take effect at the open of their effective date, and
are announced days before, so knowing them at that close is not look-ahead).

Prices (Alpaca, free; keys needed to download, engine/alpaca.py)
----------------------------------------------------------------
Split- and dividend-adjusted daily closes from config.UNIVERSE_DATA_START (2016). A
ticker is requested "as of" the last day it was a member, so a ticker later renamed
(FB, now META) or reused by another company still maps to the right company, and a
delisted one (TWTR, SIVB) is priced until its last trading day. Prices stop there:
a held stock with no more prices is closed at its last price (engine/backtest.py).
A ticker change makes the old ticker leave and the new one join on the change date.

Cache (``data/cache/universe/``, gitignored): the three membership sources (refreshed
after config.UNIVERSE_REFRESH_HOURS) and one parquet file of closes per ticker.
Current members, and stocks removed within config.UNIVERSE_EXIT_SESSIONS sessions,
are downloaded again whenever a newer session is due (dividends change every adjusted
close before them); older removed stocks are downloaded once.
"""
from __future__ import annotations

import io
import json
import logging
import re
import ssl
import time
import urllib.request
from dataclasses import dataclass, field

import numpy as np
import pandas as pd

from engine import alpaca
from engine import calendar as cal
from engine import config

log = logging.getLogger(__name__)

ET = "America/New_York"


class UniverseError(RuntimeError):
    """An index universe could not be loaded (message says why)."""


@dataclass
class UniverseData:
    """One index universe on NYSE sessions.

    Attributes:
        name:    the universe name ("SP500").
        prices:  adjusted closes (sessions x every ticker that was ever a member); NaN
                 before a ticker's first price and after its last (delisted).
        members: same shape, True where the ticker was in the index that session.
        missing: tickers that were members but have no prices (left out of ``prices``).
        counts:  number of index members per session (including those without prices).
        notes:   how the membership was assembled (for validation output).
    """

    name: str
    prices: pd.DataFrame
    members: pd.DataFrame
    missing: list[str] = field(default_factory=list)
    counts: pd.Series | None = None
    notes: list[str] = field(default_factory=list)

    def coverage(self) -> pd.Series:
        """Per session: the fraction of index members that have a price that session."""
        priced = (self.members & self.prices.notna()).sum(axis=1)
        counts = self.counts if self.counts is not None else self.members.sum(axis=1)
        return (priced / counts.replace(0, np.nan)).fillna(1.0)


def is_universe(name: str) -> bool:
    """True for an index universe name (config.UNIVERSES), e.g. "SP500"."""
    return isinstance(name, str) and name in config.UNIVERSES


def split_universe(tickers) -> tuple[list[str], list[str]]:
    """(index universe names, plain tickers) of a strategy universe."""
    tickers = list(tickers)
    return [t for t in tickers if is_universe(t)], [t for t in tickers if not is_universe(t)]


# --------------------------------------------------------------------------- #
# membership sources
# --------------------------------------------------------------------------- #
def _get(url: str) -> str:
    try:
        import certifi   # yfinance's dependency; Wikipedia's chain needs a current CA bundle
        ctx = ssl.create_default_context(cafile=certifi.where())
    except ImportError:   # pragma: no cover
        ctx = ssl.create_default_context()
    last: Exception | None = None
    for attempt in range(3):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "backpapers-engine"})
            with urllib.request.urlopen(req, timeout=120, context=ctx) as resp:
                return resp.read().decode("utf-8")
        except Exception as exc:
            last = exc
            time.sleep(2 * (attempt + 1))
    raise UniverseError(f"download failed for {url}: {last}")


def _source(name: str, key: str, refresh: bool) -> str:
    """One membership source as text, cached for UNIVERSE_REFRESH_HOURS (stale cache if offline)."""
    path = config.UNIVERSE_CACHE_DIR / f"{name}.{key}.txt"
    fresh = path.exists() and (time.time() - path.stat().st_mtime) < config.UNIVERSE_REFRESH_HOURS * 3600
    if fresh and not refresh:
        return path.read_text(encoding="utf-8")
    try:
        text = _get(config.UNIVERSES[name][f"{key}_url"])
        config.UNIVERSE_CACHE_DIR.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")
        return text
    except UniverseError as exc:
        if path.exists():
            log.warning("using cached %s %s list: %s", name, key, exc)
            return path.read_text(encoding="utf-8")
        raise


def parse_history(text: str) -> list[tuple[pd.Timestamp, frozenset[str]]]:
    """The history CSV (``date,tickers``) -> [(date, members from that date)], sorted."""
    df = pd.read_csv(io.StringIO(text))
    out = [(pd.Timestamp(d), frozenset(t.strip() for t in str(s).split(",") if t.strip()))
           for d, s in zip(df.iloc[:, 0], df.iloc[:, 1])]
    return sorted(out, key=lambda x: x[0])


_TICKER = re.compile(r"^[A-Z][A-Z0-9.]{0,6}$")


def _cell(text: str) -> str:
    """Plain text of a wikitext table cell: links, templates and markup stripped."""
    text = re.sub(r"<!--.*?-->|<ref[^>]*/>|<ref[^>]*>.*?</ref>", "", text, flags=re.S)
    text = re.sub(r"\{\{[^}|]*\|([^}|]+)[^}]*\}\}", r"\1", text)      # {{NyseSymbol|MMM}} -> MMM
    text = re.sub(r"\[\[(?:[^]|]*\|)?([^]]*)\]\]", r"\1", text)        # [[a|b]] -> b
    return text.replace("'''", "").replace("''", "").strip()


def _rows(table: str) -> list[list[str]]:
    """Data rows of a wikitext table as lists of cell texts (header rows dropped)."""
    out = []
    for block in table.split("\n|-")[1:]:
        lines = [ln for ln in block.strip().splitlines() if ln.strip()]
        if not lines or lines[0].lstrip().startswith("!"):
            continue
        cells: list[str] = []
        for ln in lines:
            ln = ln.strip()
            if ln.startswith("|}"):
                break
            if ln.startswith("|"):
                parts = ln.lstrip("|").split("||")
                cells += parts
            elif cells:
                cells[-1] += " " + ln
        out.append([_cell(c) for c in cells])
    return out


def _table(wikitext: str, table_id: str) -> str:
    start = wikitext.find(f'id="{table_id}"')
    if start < 0:
        raise UniverseError(f"Wikipedia table {table_id!r} not found (the page layout changed)")
    end = wikitext.find("\n|}", start)
    return wikitext[start:end if end > 0 else None]


def parse_current(wikitext: str, min_members: int = 400) -> set[str]:
    """Today's members from the "List of S&P 500 companies" wikitext (its "constituents" table)."""
    out = {r[0] for r in _rows(_table(wikitext, "constituents")) if r and _TICKER.match(r[0])}
    if len(out) < min_members:
        raise UniverseError(f"only {len(out)} current members parsed from Wikipedia (the page layout changed?)")
    return out


def parse_changes(wikitext: str) -> pd.DataFrame:
    """Dated changes from the "Historical components" wikitext: columns date, added, removed ("" if none)."""
    rows = []
    for r in _rows(_table(wikitext, "changes")):
        if len(r) < 5:
            continue
        try:
            date = pd.Timestamp(r[0])
        except (ValueError, TypeError):
            continue
        added = r[1] if _TICKER.match(r[1]) else ""
        removed = r[3] if _TICKER.match(r[3]) else ""
        if added or removed:
            rows.append({"date": date.normalize(), "added": added, "removed": removed})
    return pd.DataFrame(rows, columns=["date", "added", "removed"])


def build_membership(history: list[tuple[pd.Timestamp, frozenset[str]]], changes: pd.DataFrame,
                     current: set[str], sessions: pd.DatetimeIndex) -> tuple[pd.DataFrame, list[str]]:
    """Boolean members frame (sessions x tickers) and notes on how it was assembled (module docstring)."""
    notes = []
    base_date = history[-1][0]
    snaps = [(d, set(s)) for d, s in history]
    later = changes[changes["date"] > base_date].sort_values("date", kind="stable")
    current = set(current)
    if len(sessions):
        # the hand-edited list of today's members lags the dated changes: a recent change wins
        # where the two disagree, and a change dated after the last session is not applied
        # early even if the list already shows it (no look-ahead)
        last = sessions[-1]
        recent = later[(later["date"] <= last)
                       & (later["date"] > last - pd.Timedelta(days=config.UNIVERSE_LIST_LAG_DAYS))]
        for _, ch in recent.iterrows():
            current.discard(ch["removed"])
            if ch["added"]:
                current.add(ch["added"])
        for _, ch in later[later["date"] > last].iloc[::-1].iterrows():
            if ch["added"]:
                current.discard(ch["added"])
            if ch["removed"]:
                current.add(ch["removed"])
        later = later[later["date"] <= last]
    final = set(snaps[-1][1])
    for _, ch in later.iterrows():
        final.discard(ch["removed"])
        if ch["added"]:
            final.add(ch["added"])
    extra, missing = sorted(final - current), sorted(current - final)
    recon = base_date + pd.Timedelta(days=1)     # every later change is dated on or after this
    first_after = sessions[sessions >= recon]
    if (extra or missing) and len(first_after):
        notes.append(f"not explained by the dated changes, applied on {first_after[0]:%Y-%m-%d}: "
                     f"left {', '.join(extra) or 'none'}; joined {', '.join(missing) or 'none'}")
    # snapshots after the history: reconciliation first, then each dated change
    state = set(snaps[-1][1])
    if extra or missing:
        state = (state - set(extra)) | set(missing)
        snaps.append((recon, set(state)))
    for date, grp in later.groupby("date", sort=True):
        for _, ch in grp.iterrows():
            state.discard(ch["removed"])
            if ch["added"]:
                state.add(ch["added"])
        snaps.append((pd.Timestamp(date), set(state)))
    if state != current and len(sessions):
        # an older dated change the list still contradicts: the list wins from the session after
        # the last change, a fixed date (never "today", which would rewrite yesterday's rows)
        after = (snaps[-1][0] if len(snaps) > len(history) else recon - pd.Timedelta(days=1)) + pd.Timedelta(days=1)
        fix = sessions[sessions >= after]
        if len(fix):
            notes.append(f"set to today's list on {fix[0]:%Y-%m-%d}")
            snaps.append((fix[0], set(current)))
    notes.insert(0, f"history to {base_date:%Y-%m-%d}, {len(later)} dated change(s) since, "
                    f"{len(current)} members today")
    dates = pd.DatetimeIndex([d for d, _ in snaps])
    pos = dates.searchsorted(sessions, side="right") - 1        # last snapshot on or before each session
    tickers = sorted(set().union(*(snaps[p][1] for p in set(pos.tolist()) if p >= 0)))
    col = {t: k for k, t in enumerate(tickers)}
    arr = np.zeros((len(sessions), len(tickers)), dtype=bool)
    for p in set(pos.tolist()):
        if p < 0:
            continue
        rows = np.nonzero(pos == p)[0]
        cols = [col[t] for t in snaps[p][1]]
        arr[np.ix_(rows, cols)] = True
    return pd.DataFrame(arr, index=sessions, columns=tickers), notes


def load_membership(name: str, sessions: pd.DatetimeIndex, refresh: bool = False) -> tuple[pd.DataFrame, list[str]]:
    """Members frame for ``name`` on ``sessions`` (downloads cached sources; module docstring)."""
    history = parse_history(_source(name, "history", refresh))
    changes = parse_changes(_source(name, "changes", refresh))
    current = parse_current(_source(name, "current", refresh))
    return build_membership(history, changes, current, sessions)


# --------------------------------------------------------------------------- #
# prices
# --------------------------------------------------------------------------- #
def _price_dir():
    return config.UNIVERSE_CACHE_DIR / "prices"


def _index_path():
    return _price_dir() / "index.json"


def _safe(ticker: str) -> str:
    return "".join(c if c.isalnum() or c in "-_." else "_" for c in ticker)


def _no_prices() -> pd.Series:
    return pd.Series(dtype=float, index=pd.DatetimeIndex([]))


def daily_closes(bars: list[dict]) -> pd.Series:
    """Alpaca daily bars -> closes indexed by session date (New York)."""
    if not bars:
        return _no_prices()
    idx = pd.to_datetime([b["t"] for b in bars], utc=True).tz_convert(ET).tz_localize(None).normalize()
    s = pd.Series([float(b["c"]) for b in bars], index=idx)
    return s[~s.index.duplicated(keep="last")].sort_index()


def fetch_closes(fetch: alpaca.Fetch, symbols: list[str], asof: pd.Timestamp | None,
                 end: pd.Timestamp) -> dict[str, pd.Series]:
    """Adjusted daily closes for ``symbols`` (one request series, following page tokens)."""
    params = {"symbols": ",".join(symbols), "timeframe": "1Day",
              "start": f"{pd.Timestamp(config.UNIVERSE_DATA_START):%Y-%m-%d}T00:00:00Z",
              "end": f"{pd.Timestamp(end):%Y-%m-%d}T23:00:00Z", "adjustment": "all",
              "feed": config.ALPACA_FEED, "limit": 10000, "sort": "asc"}
    if asof is not None:
        params["asof"] = f"{pd.Timestamp(asof):%Y-%m-%d}"
    bars: dict[str, list[dict]] = {}
    while True:
        page = fetch("bars", params)
        for sym, rows in (page.get("bars") or {}).items():
            bars.setdefault(sym, []).extend(rows)
        token = page.get("next_page_token")
        if not token:
            break
        params = dict(params, page_token=token)
    return {s: daily_closes(b) for s, b in bars.items()}


def load_prices(members: pd.DataFrame, end: pd.Timestamp, fetch: alpaca.Fetch | None = None,
                batch: int = 100) -> tuple[pd.DataFrame, list[str]]:
    """Adjusted closes for every ticker in ``members`` (cached; see module docstring).

    ``fetch`` defaults to Alpaca with the keys from the environment / .env; without
    keys only the cache is used. Returns (prices on members.index, tickers without prices).
    """
    if fetch is None:
        keys = alpaca.api_keys()
        fetch = alpaca.http_fetch(keys) if keys else None
    sessions = members.index
    end = pd.Timestamp(end)
    index = json.loads(_index_path().read_text(encoding="utf-8")) if _index_path().exists() else {}
    last_member = {t: sessions[np.nonzero(members[t].to_numpy())[0][-1]] for t in members.columns
                   if members[t].any()}
    recent = sessions[max(0, len(sessions) - 1 - config.UNIVERSE_EXIT_SESSIONS)]
    wanted: dict[str, tuple[pd.Timestamp | None, bool]] = {}
    for t, last in last_member.items():
        current = last >= sessions[-1]
        asof = None if current else last
        live = last >= recent
        wanted[t] = (asof, live)
    todo: dict[str | None, list[str]] = {}
    for t, (asof, live) in wanted.items():
        key = None if asof is None else f"{asof:%Y-%m-%d}"
        info = index.get(t)
        have = info is not None and (_price_dir() / f"{_safe(t)}.parquet").exists()
        stale = (not have or info.get("asof") != key
                 or (live and pd.Timestamp(info.get("end", "1900-01-01")) < end))
        if stale:
            todo.setdefault(key, []).append(t)
    if todo and fetch is not None:
        _price_dir().mkdir(parents=True, exist_ok=True)
        n = sum(len(v) for v in todo.values())
        log.info("universe prices: downloading %d tickers from Alpaca", n)
        for key, tickers in todo.items():
            for k in range(0, len(tickers), batch):
                chunk = tickers[k:k + batch]
                got = fetch_closes(fetch, chunk, None if key is None else pd.Timestamp(key), end)
                for t in chunk:
                    s = got.get(t)
                    s = _no_prices() if s is None or s.empty else s[s.index <= end]
                    s.to_frame("close").to_parquet(_price_dir() / f"{_safe(t)}.parquet")
                    index[t] = {"asof": key, "end": f"{end:%Y-%m-%d}", "rows": int(len(s))}
                _index_path().write_text(json.dumps(index, indent=0, sort_keys=True), encoding="utf-8")
    elif todo:
        log.warning("universe prices: %d tickers need downloading but no Alpaca keys are set (using the cache)",
                    sum(len(v) for v in todo.values()))
    cols, missing = {}, []
    for t in wanted:
        path = _price_dir() / f"{_safe(t)}.parquet"
        s = pd.read_parquet(path)["close"] if path.exists() else _no_prices()
        if s.empty:
            missing.append(t)
            continue
        s = s[(s.index <= end) & (s > 0)]
        if s.empty:
            missing.append(t)
            continue
        last = s.index.max()
        filled = s.reindex(s.index.union(sessions)).ffill(limit=5).reindex(sessions)
        filled[filled.index > last] = np.nan
        cols[t] = filled
    prices = pd.DataFrame(cols, index=sessions).reindex(columns=sorted(cols))
    return prices, sorted(missing)


def load(name: str, sessions: pd.DatetimeIndex, refresh: bool = False,
         fetch: alpaca.Fetch | None = None) -> UniverseData:
    """Membership and prices of universe ``name`` on NYSE ``sessions``. Raises UniverseError if unusable."""
    if not is_universe(name):
        raise UniverseError(f"unknown universe {name!r}; known: {', '.join(config.UNIVERSES)}")
    members, notes = load_membership(name, sessions, refresh)
    prices, missing = load_prices(members, sessions[-1], fetch)
    if prices.shape[1] == 0:
        raise UniverseError(f"no {name} prices: set APCA_API_KEY_ID / APCA_API_SECRET_KEY (README) "
                            "so they can be downloaded from Alpaca")
    counts = members.sum(axis=1)
    members = members.reindex(columns=prices.columns, fill_value=False)
    return UniverseData(name, prices, members, missing, counts, notes)


def prefetch(names: list[str], end: pd.Timestamp | None = None) -> list[str]:
    """Fill the cache of each universe through the last completed NYSE session. Returns the names that failed."""
    end = cal.last_completed_session() if end is None else end
    failed = []
    for n in sorted(set(names)):
        try:
            load(n, cal.sessions(config.DATA_START, end))
        except Exception as exc:
            log.warning("universe %s could not be loaded: %s", n, exc)
            failed.append(n)
    return failed
