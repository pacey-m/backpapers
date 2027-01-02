"""Index universes without survivorship bias: point-in-time S&P 500 members and their prices.

A daily strategy may list an index name from config.UNIVERSES (``"SP500"``) in its
universe. On each decision date it then sees the stocks that were in the index on
that date, including the ones later removed, merged away or bankrupt, so its
backtest does not only pick from today's survivors.

Membership (free)
-----------------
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

Prices (engine/download.py: universe)
-------------------------------------
Split- and dividend-adjusted daily closes from config.UNIVERSE_DATA_START (2016). Today's
members come from Yahoo, stocks that left the index from Alpaca (Yahoo forgets them): such a
ticker is requested "as of" the last day it was a member, so a ticker later renamed
(FB, now META) or reused by another company still maps to the right company, and a
delisted one (TWTR, SIVB) is priced until its last trading day. Prices stop there:
a held stock with no more prices is closed at its last price (engine/backtest.py).
A ticker change makes the old ticker leave and the new one join on the change date.

Files (engine/store.py; in the data vault, else downloaded into the local folder by
engine/download.py): the three membership sources, ``universe/<NAME>.<history|changes|current>.txt``,
and one file of closes per ticker, ``daily/sp500/<TICKER>.csv``, with ``index.json`` saying how
far each goes. Members, and stocks removed within the last config.UNIVERSE_EXIT_SESSIONS
sessions, are kept up to date; the prices of others are final.
"""
from __future__ import annotations

import io
import logging
import re
from dataclasses import dataclass, field
from pathlib import Path

import numpy as np
import pandas as pd

from engine import bars as daily_bars
from engine import config, store, web

log = logging.getLogger(__name__)

SOURCES = ("history", "changes", "current")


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
        accounts: the members' company accounts (engine/accounts.py), or None.
        base:    ``prices`` before they are scaled to today's level: the stored index, whose old
                 rows never change (engine/store.py). None for a universe built by hand.
    """

    name: str
    prices: pd.DataFrame
    members: pd.DataFrame
    missing: list[str] = field(default_factory=list)
    counts: pd.Series | None = None
    notes: list[str] = field(default_factory=list)
    base: pd.DataFrame | None = None
    accounts: object | None = None       # engine.accounts.AccountsData, for an index "with accounts"
    bars: object | None = None           # market -> its daily bars with this index's stocks (engine/bars.py)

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
def source_name(name: str) -> str:
    """The index whose members and prices ``name`` uses ("SP500_ACCOUNTS" -> "SP500")."""
    return config.UNIVERSES[name].get("same_as", name)


def source_path(root: Path, name: str, key: str) -> Path:
    return root / "universe" / f"{source_name(name)}.{key}.txt"


def fetch_source(name: str, key: str) -> str:
    """One membership source, downloaded now and checked to parse (so a changed page never replaces a good copy)."""
    text = web.get(config.UNIVERSES[name][f"{key}_url"], timeout=120, tries=3).decode("utf-8")
    {"history": parse_history, "changes": parse_changes, "current": parse_current}[key](text)
    return text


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


def current_ciks(wikitext: str) -> dict[str, int]:
    """{ticker: the SEC's company number} of today's members, from the same table."""
    rows = [r for r in _rows(_table(wikitext, "constituents")) if r and _TICKER.match(r[0])]
    return {r[0]: int(c) for r in rows if (c := next((x for x in r[1:] if re.fullmatch(r"0\d{9}", x)), None))}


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


def load_membership(name: str, sessions: pd.DatetimeIndex, root: Path) -> tuple[pd.DataFrame, list[str]]:
    """Members frame for ``name`` on ``sessions`` from the sources stored in ``root``, and notes."""
    try:
        text = {k: source_path(root, name, k).read_text(encoding="utf-8") for k in SOURCES}
    except FileNotFoundError as exc:
        raise UniverseError(f"the {name} membership files are missing: {exc}") from exc
    return build_membership(parse_history(text["history"]), parse_changes(text["changes"]),
                            parse_current(text["current"]), sessions)


# --------------------------------------------------------------------------- #
# prices
# --------------------------------------------------------------------------- #
GROUPS = {"SP500": "sp500", "SP500_ACCOUNTS": "sp500"}      # universe -> folder of its daily files


def stored_stocks(root: Path | None = None, names=GROUPS) -> set[str]:
    """Every stock with stored prices that ever was in one of the indices ``names``."""
    root = root or store.vault() or store.local()
    return {p.stem for g in {GROUPS[n] for n in names} for p in (root / "daily" / g).glob("*.csv")}


def last_membership(members: pd.DataFrame) -> dict[str, pd.Timestamp]:
    """{ticker: the last session it was a member}, for every ticker that ever was one."""
    arr, idx = members.to_numpy(bool), members.index
    return {t: idx[np.nonzero(arr[:, k])[0][-1]] for k, t in enumerate(members.columns) if arr[:, k].any()}


def members_today(members: pd.DataFrame) -> list[str]:
    """The tickers that are members on the last session."""
    return list(members.columns[members.iloc[-1].to_numpy(bool)])


def wanted_prices(members: pd.DataFrame, done: dict[str, dict], end: pd.Timestamp) -> dict[str, list[str]]:
    """{"as of" day: stocks that left the index on it whose stored prices are missing or due an update}.

    ``done`` is index.json: {ticker: {"asof": ..., "end": last session asked for}}.
    """
    sessions = members.index
    recent = sessions[max(0, len(sessions) - 1 - config.UNIVERSE_EXIT_SESSIONS)]
    todo: dict[str, list[str]] = {}
    for t, last in last_membership(members).items():
        if last >= sessions[-1]:
            continue
        asof = f"{last:%Y-%m-%d}"
        info = done.get(t)
        if (info is None or info["asof"] != asof
                or (last >= recent and pd.Timestamp(info["end"]) < pd.Timestamp(end))):
            todo.setdefault(asof, []).append(t)
    return todo


def load(name: str, sessions: pd.DatetimeIndex, root: Path | None = None) -> UniverseData:
    """Membership and prices of universe ``name`` on NYSE ``sessions``, from the data vault (or
    ``root``). Without a vault copy they are downloaded into the local folder first (Alpaca keys
    needed). Raises UniverseError if unusable."""
    if not is_universe(name):
        raise UniverseError(f"unknown universe {name!r}; known: {', '.join(config.UNIVERSES)}")
    group = GROUPS[name]
    if root is None:
        root = store.vault()
        if root is None or not (root / "daily" / group / "index.json").exists():
            from engine import download
            root = store.local()
            problems = download.universe(root, name, sessions[-1])
            if problems:
                log.warning("%s: %s", name, "; ".join(problems))
    members, notes = load_membership(name, sessions, root)
    base, prices, missing = {}, {}, []
    for t in last_membership(members):
        rows = store.read_daily(root, group, t)
        rows = rows[(rows.index <= sessions[-1]) & (rows["index"] > 0)] if rows is not None else None
        if rows is None or rows.empty:
            missing.append(t)
            continue
        s = rows["index"]
        filled = s.reindex(s.index.union(sessions)).ffill(limit=5).reindex(sessions)
        filled[filled.index > s.index[-1]] = np.nan
        base[t], prices[t] = filled, filled * store.scale(rows)
    if not prices:
        raise UniverseError(f"no {name} prices: set APCA_API_KEY_ID / APCA_API_SECRET_KEY (README) "
                            "so they can be downloaded from Alpaca")
    cols = sorted(prices)
    counts = members.sum(axis=1)
    base = pd.DataFrame(base, index=sessions)[cols]
    accounts = None
    if config.UNIVERSES[name].get("accounts"):
        from engine import accounts as acc
        try:
            accounts = acc.load(root, base)
        except FileNotFoundError as exc:
            raise UniverseError(f"{exc} (the nightly collection of the data vault downloads them)") from exc
    return UniverseData(name, pd.DataFrame(prices, index=sessions)[cols], members.reindex(columns=cols, fill_value=False),
                        sorted(missing), counts, notes, base, accounts,
                        lambda market: daily_bars.of_index(market.bars, group, cols, sessions[-1]))
