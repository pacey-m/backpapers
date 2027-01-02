"""Market data for a run: prices, forex carry, futures rolls, index members, minute bars, factors.

Where it comes from
-------------------
Everything is read from files (engine/store.py): the private data vault, which engine/collect.py
brings up to date once a day, or the local folder ``data/cache/`` for a series the vault does not
have yet, which is then downloaded once (engine/download.py). So a run makes no requests for
anything the library already uses.

The market ends on the last session the vault is complete for (``store.through``), or on the last
completed session where there is no vault.

* Prices: Yahoo closes adjusted for splits and dividends (total returns).
* Cash rate: the effective federal funds rate, per session, known the day before (engine/forex.py:
  cash_rate). Borrowed cash pays it; idle cash earns nothing (engine/costs.py).
* Bid-ask spreads of stocks and ETFs: measured once per ticker (engine/download.py: spreads).
* Factors: Ken French's daily FF5 (2x3) and momentum, as fractions.

Calendars
---------
Crypto pairs ("BTC-USD", calendar.is_crypto) trade every day, so they get their own
:class:`MarketData` on the crypto calendar, attached to the NYSE one as ``market.crypto``;
currency pairs ("EUR_USD") one on weekdays, ``market.forex``, with the ECB's reference rates and
the rollover rates as ``carry`` (engine/forex.py); futures ("ES=F") one on NYSE sessions,
``market.futures``, with continuous contracts, the roll yield as ``carry`` and the roll dates as
``rolls`` (engine/futures.py). An index name ("SP500") puts the index's point-in-time members and
their prices into ``market.universes`` (engine/universe.py).

``market.for_universe(universe)`` returns the market a strategy runs on. If the latest close of one
of its own tickers is not there yet (Yahoo late, a foreign holiday), that market ends at the
ticker's last real close, so no fake 0% day is ever recorded; other strategies are not held back.
"""
from __future__ import annotations

import dataclasses
import io
import logging
import zipfile
from dataclasses import dataclass, field
from typing import Callable

import numpy as np
import pandas as pd

from engine import calendar as cal
from engine import bars as daily_bars
from engine import config, store, web
from engine import universe as uni

log = logging.getLogger(__name__)

#: provider(ticker, start) -> closes indexed by date: the tests' stand-in for the stored files.
PriceProvider = Callable[[str, pd.Timestamp], pd.Series]
FACTORS_FILE = "factors/ff5_mom_daily.csv"


# --------------------------------------------------------------------------- #
# MarketData: everything the backtest needs, aligned on one calendar's sessions
# --------------------------------------------------------------------------- #
class MarketError(ValueError):
    """The market data a strategy needs is not loaded (e.g. no crypto market), or its universe mixes calendars."""


@dataclass
class MarketData:
    """Aligned market data for one run, on one calendar.

    Attributes:
        prices:   adjusted closes, index = sessions from DATA_START to ``end``,
                  one column per ticker; NaN before a ticker's inception.
        rf:       the cash rate per session (fractions, same index), paid on borrowed cash.
        cal:      calendar_frame for the same sessions (Context flags).
        end:      last completed session (last row of ``prices``).
        factors:  daily Fama-French factors (fractions) or None if unavailable.
        intraday: minute data for intraday strategies (engine.intraday.IntradayData)
                  or None when no intraday strategy needs it or it could not be loaded.
        calendar: "nyse", "crypto", "forex" or "futures" (config.CALENDARS).
        crypto:   the crypto-calendar MarketData loaded alongside an NYSE one (or None).
        forex:    the forex-calendar MarketData loaded alongside an NYSE one (or None).
        futures:  the futures-calendar MarketData loaded alongside an NYSE one (or None).
        carry:    forex: annual rollover rate r(base) - r(quote) per session and pair,
                  known at that session's close (engine/forex.py), credited to returns.
                  futures: annual roll yield per ticker (engine/futures.py), a signal
                  only (config.CALENDARS "credit_carry"). Else None.
        rolls:    futures: True where a ticker rolls to its next contract at that
                  session's close (which trades the position twice); else None.
        universes: index universes loaded alongside an NYSE market ({"SP500": UniverseData}).
        members:  on a market made by for_universe for an index universe: True where a
                  ticker was an index member that session (columns = member tickers); else None.
        accounts: for an index "with accounts": the members' reported figures (engine/accounts.py).
        base:     ``prices`` before each column is scaled to its last real price: the stored
                  index, whose old rows never change (engine/store.py). report.MarketHasher
                  tells by it whether old data changed. None for a market built by hand.
        bars:     the daily opens, highs, lows and volumes (engine/bars.py: DailyBars), read when a strategy asks
                  for them; None on a market without any (forex, built by hand).
        spreads:  half the bid-ask spread per ticker, in bps, where one is known (engine/costs.py).
        clock_end: the last completed session by the clock (None: same as ``end``). Later than
                  ``end`` when data lags: the ledger starts new strategies and versions after
                  this session, so none is credited with a session from before it existed.
    """

    prices: pd.DataFrame
    rf: pd.Series
    cal: pd.DataFrame
    end: pd.Timestamp
    factors: pd.DataFrame | None = None
    intraday: object | None = None
    calendar: str = "nyse"
    crypto: "MarketData | None" = None
    forex: "MarketData | None" = None
    futures: "MarketData | None" = None
    carry: pd.DataFrame | None = None
    rolls: pd.DataFrame | None = None
    universes: dict = field(default_factory=dict)
    members: pd.DataFrame | None = None
    accounts: object | None = None   # an index with accounts: engine.accounts.AccountsData
    universe_key: tuple | None = None
    carry_error: str | None = None   # forex: why the rollover rates are missing (fails data_coverage)
    data_error: str | None = None    # futures: why the vault's data is missing (fails data_coverage)
    clock_end: pd.Timestamp | None = None
    base: pd.DataFrame | None = None
    spreads: dict[str, float] = field(default_factory=dict)
    bars: object | None = None       # engine.bars.DailyBars
    _derived: dict = field(default_factory=dict, repr=False)

    @property
    def spec(self) -> dict:
        """This calendar's settings (config.CALENDARS): periods_per_year, costs, benchmark_id."""
        return config.CALENDARS[self.calendar]

    @property
    def periods_per_year(self) -> int:
        return int(self.spec["periods_per_year"])

    def for_universe(self, universe) -> "MarketData":
        """The market a strategy trading ``universe`` runs on: this one, its crypto, forex or futures
        companion, or (for an index universe such as "SP500") a market with the index's stocks;
        cut to the last session on which its own tickers have a real close (:meth:`_complete`).

        Raises MarketError if the universe mixes calendars or that market was not loaded.
        """
        names, plain = uni.split_universe(universe)
        try:
            name = cal.calendar_of(plain)
        except ValueError as exc:
            raise MarketError(str(exc)) from exc
        if names:
            return self._index_market(names, plain, name)._complete(plain)
        if name == self.calendar:
            return self._complete(plain)
        companion = {cal.CRYPTO: self.crypto, cal.FOREX: self.forex, cal.FUTURES: self.futures}.get(name)
        if companion is not None:
            return companion._complete(plain)
        raise MarketError(f"no {name} market data was loaded for {list(universe)}")

    def _complete(self, tickers: list[str]) -> "MarketData":
        """This market up to the last session on which ``tickers`` (and the index's members) all have
        a real close. One more than config.LATE_SESSIONS behind is dead, not late: it keeps its
        missing prices and fails validation. An index member gets config.LATE_MEMBER_SESSIONS: after
        that it was delisted, and the backtest closes it at its last price."""
        if "last_row" not in self._derived:
            priced = self.prices.notna().to_numpy()
            last = np.where(priced.any(axis=0), len(priced) - 1 - priced[::-1].argmax(axis=0), -1) if len(priced) else []
            self._derived["last_row"] = dict(zip(self.prices.columns, last))
        last_row = self._derived["last_row"]
        end = len(self.prices) - 1
        while True:
            late = [last_row[t] for t in tickers if t in last_row and end - config.LATE_SESSIONS <= last_row[t] < end]
            if self.members is not None and end >= 0:
                now = self.members.columns[self.members.iloc[end].to_numpy(bool)]
                rows = np.array([last_row.get(t, -1) for t in now])
                if len(rows) and (rows >= end).mean() < 0.9:     # that day's prices are not all in yet
                    late.append(end - 1)
                late += rows[(rows < end) & (rows >= end - config.LATE_MEMBER_SESSIONS)].tolist()
            if not late:
                break
            end = min(late)
        return self.until(self.prices.index[end]) if 0 <= end < len(self.prices) - 1 else self

    def until(self, end: pd.Timestamp) -> "MarketData":
        """This market cut to end at session ``end`` (minute data is shared, not copied)."""
        key = ("until", pd.Timestamp(end))
        if key not in self._derived:
            cut = {f: getattr(self, f).loc[:end] for f in ("prices", "rf", "cal", "carry", "rolls", "members", "base")
                   if getattr(self, f) is not None}
            self._derived[key] = dataclasses.replace(self, **cut, end=cut["prices"].index[-1],
                                                     clock_end=self.clock_end or self.end, _derived={})
        return self._derived[key]

    def _index_market(self, names: list[str], plain: list[str], calendar: str) -> "MarketData":
        """The market of a universe with an index name (see the module docstring)."""
        key = (names[0], tuple(sorted(plain)))
        if self.members is not None:
            if self.universe_key == key:
                return self
            raise MarketError(f"this market was built for {self.universe_key}, not {key}")
        if len(names) > 1:
            raise MarketError(f"a universe may contain one index, not {names}")
        if calendar != cal.NYSE or self.calendar != cal.NYSE:
            raise MarketError(f"index universe {names[0]} trades on NYSE; it cannot be mixed with {plain}")
        if key in self._derived:
            return self._derived[key]
        data = self.universes.get(names[0])
        if data is None:
            raise MarketError(f"no {names[0]} data was loaded (index members and their prices come from "
                              "Alpaca: set APCA_API_KEY_ID / APCA_API_SECRET_KEY, see README)")
        overlap = sorted(t for t in plain if t in data.members.columns or t in data.missing)
        if overlap:
            raise MarketError(f"{overlap} are {names[0]} members; the index already includes them, "
                              "so list only tickers outside it (e.g. SPY)")
        own = self.prices[[t for t in plain if t in self.prices.columns]]
        prices = pd.concat([own, data.prices.reindex(self.prices.index)], axis=1)
        members = data.members.reindex(self.prices.index, fill_value=False)
        base = None
        if data.base is not None and (self.base is not None or not len(own.columns)):
            parts = [self.base[list(own.columns)]] if len(own.columns) else []
            base = pd.concat([*parts, data.base.reindex(self.prices.index)], axis=1)
        market = MarketData(prices=prices, rf=self.rf, cal=self.cal, end=self.end, factors=self.factors,
                            calendar=cal.NYSE, universes=self.universes, members=members, universe_key=key,
                            accounts=data.accounts, bars=data.bars(self) if data.bars else None,
                            clock_end=self.clock_end, base=base, spreads=self.spreads)
        self._derived[key] = market
        return market


def make_market(prices: pd.DataFrame, rf: pd.Series | float = 0.0, factors: pd.DataFrame | None = None,
                intraday=None, calendar: str = cal.NYSE, crypto: MarketData | None = None,
                carry: pd.DataFrame | None = None, forex: MarketData | None = None,
                universes: dict | None = None, rolls: pd.DataFrame | None = None,
                futures: MarketData | None = None, base: pd.DataFrame | None = None,
                spreads: dict[str, float] | None = None, bars=None) -> MarketData:
    """Build MarketData from in-memory data (used by tests and by load_market).

    ``prices`` must be indexed by sessions of ``calendar``. ``rf`` may be a scalar daily rate.
    A forex market without ``carry`` gets zero carry (engine/forex.py: zero_carry). A
    futures market may have ``carry`` (roll yield, a signal) and ``rolls`` (roll dates).
    """
    prices = prices.sort_index()
    idx = pd.DatetimeIndex(prices.index)
    if isinstance(rf, (int, float)):
        rf = pd.Series(float(rf), index=idx)
    rf = rf.reindex(idx).ffill().bfill().fillna(0.0)
    frame = cal.calendar_frame(idx[0], idx[-1], calendar)
    missing = idx.difference(frame.index)
    if len(missing):
        raise ValueError(f"price index has dates that are not {calendar} sessions, e.g. {missing[0].date()}")
    if calendar == cal.FOREX and carry is None:
        from engine import forex as fx
        carry = fx.zero_carry(list(prices.columns), idx)
    if carry is not None and calendar == cal.FOREX:
        carry = carry.reindex(idx).ffill().fillna(0.0)
    elif carry is not None:    # futures roll yield: NaN where unknown (no next contract priced)
        carry = carry.reindex(idx).ffill()
    if rolls is not None:
        rolls = rolls.reindex(idx).fillna(False).astype(bool)
    return MarketData(prices=prices, rf=rf.rename("rf"), cal=frame.loc[idx], end=idx[-1], factors=factors,
                      intraday=intraday, calendar=calendar, crypto=crypto, forex=forex, futures=futures,
                      carry=carry, rolls=rolls, universes=dict(universes or {}), base=base, spreads=dict(spreads or {}),
                      bars=bars)


# --------------------------------------------------------------------------- #
# daily closes
# --------------------------------------------------------------------------- #
_ASKED: set[tuple[str, str]] = set()      # downloaded by this process already: never asked for twice


def load_daily(group: str, tickers: list[str], end: pd.Timestamp) -> dict[str, pd.DataFrame]:
    """The stored rows (close, index) of ``tickers`` in ``group`` ("nyse" or "crypto") up to ``end``.

    From the vault; a ticker it lacks (or stopped updating: no strategy used it) comes from the
    local folder, downloaded first when that has nothing up to ``end``. A ticker without any
    prices is left out.
    """
    from engine import download

    fresh = end - pd.Timedelta(days=20)
    out = {t: rows for t in tickers if (rows := store.read_daily(store.vault(), group, t)) is not None}
    rest = [t for t in tickers if t not in out or not len(out[t]) or out[t].index[-1] < fresh]
    here = {t: store.read_daily(store.local(), group, t) for t in rest}
    ask = [t for t in rest if (here[t] is None or here[t].index[-1] < end) and (group, t) not in _ASKED]
    if ask:
        for problem in download.daily(store.local(), group, ask, end):
            log.warning("%s", problem)
        _ASKED.update((group, t) for t in ask)
        here |= {t: store.read_daily(store.local(), group, t) for t in ask}
    for t in rest:
        if here[t] is not None and (t not in out or here[t].index[-1] > out[t].index[-1]):
            out[t] = here[t]
    return {t: rows[rows.index <= end] for t, rows in out.items() if (rows.index <= end).any()}


def daily_closes(ticker: str, end: pd.Timestamp) -> pd.Series:
    """Adjusted closes of one stock, ETF, index, coin or currency pair up to ``end`` (empty if unknown)."""
    name = cal.calendar_of_ticker(ticker)
    if name == cal.FOREX:
        from engine import forex as fx
        ensure_forex(end)
        s = fx.closes([ticker])[ticker]
        return s[s.index <= end]
    rows = load_daily(name, [ticker], end).get(ticker)
    return store.adjusted(rows) if rows is not None else pd.Series(dtype=float, index=pd.DatetimeIndex([]))


def ensure_forex(end: pd.Timestamp) -> None:
    """Download the ECB and FRED files into the local folder if the vault does not have them."""
    from engine import download
    from engine import forex as fx

    vault, key = store.vault(), ("forex", "")
    if key in _ASKED or (vault is not None and (vault / fx.ECB_FILE).exists() and (vault / fx.RATES_FILE).exists()):
        return
    _ASKED.add(key)
    ecb = store.local() / fx.ECB_FILE
    if not (ecb.exists() and (store.local() / fx.RATES_FILE).exists() and store.read_csv(ecb).index[-1] >= end):
        for problem in download.forex(store.local(), end):
            log.warning("%s", problem)


def half_spreads(tickers: list[str]) -> dict[str, float]:
    """Half the bid-ask spread (bps) of the stocks and ETFs in ``tickers`` that have one, measured
    first for a ticker that was never looked at (Alpaca keys needed)."""
    from engine import download

    known = store.read_spreads(store.local()) | store.read_spreads(store.vault())
    new = sorted(t for t in tickers if t not in known and ("spread", t) not in _ASKED)
    if new:
        for problem in download.spreads(store.local(), new):
            log.warning("%s", problem)
        _ASKED.update(("spread", t) for t in new)
        known |= store.read_spreads(store.local())
    return {t: known[t] for t in tickers if t in known and known[t] == known[t]}


def missing_minutes(tickers: list[str]) -> list[str]:
    """The ``tickers`` whose minute history the vault does not hold (yet). Only engine/collect.py
    downloads minute history, at night. [] on a machine without the vault."""
    from engine import intraday as intra

    root = store.vault()
    if root is None:
        return []
    return [t for t in tickers if (name := cal.calendar_of_ticker(t)) in intra.GROUPS
            and not store.has_minutes(root, intra.GROUPS[name], t, market_end(name))]


def prefetch(instruments: list[str], intraday: bool = False) -> list[str]:
    """Download what the vault lacks of ``instruments`` into the local folder, so that code run
    later without keys or patience (the pipeline's child processes) finds it there. Returns what
    could not be loaded, one line each."""
    from engine import intraday as intra

    problems = []
    names, plain = uni.split_universe(instruments)
    for n in names:
        try:
            uni.load(n, cal.sessions(config.DATA_START, market_end(cal.NYSE)))
        except Exception as exc:
            problems.append(f"{n}: {exc}")
    for name in (cal.NYSE, cal.CRYPTO, cal.FOREX):
        mine = [t for t in plain if cal.calendar_of_ticker(t) == name]
        if not mine:
            continue
        end = market_end(name)
        if name == cal.FOREX:
            from engine import forex as fx
            ensure_forex(end)
            try:
                fx.ecb_rates(), fx.load_rates()
            except fx.ForexError as exc:
                problems.append(str(exc))
        else:
            got = load_daily(name, mine, end)
            problems += [f"{t}: no daily prices" for t in mine if t not in got]
            if name == cal.NYSE:
                half_spreads(mine)
        if intraday:
            problems += intra.prefetch(mine, end, name)
    return problems


def market_end(calendar: str, now_utc: pd.Timestamp | None = None) -> pd.Timestamp:
    """The last session of ``calendar`` a run covers: the last completed one, or the last one the
    vault is complete for."""
    end = cal.last_completed_session(now_utc, calendar)
    through = store.through(calendar)
    return end if through is None else min(end, through)


# --------------------------------------------------------------------------- #
# Fama-French factors
# --------------------------------------------------------------------------- #
def parse_french_csv(text: str) -> pd.DataFrame:
    """Parse a Ken French daily CSV (text) into a DataFrame of fractions.

    The files have free-text header lines, a column header line starting with a
    comma, rows ``YYYYMMDD, v1, v2, ...`` in percent, and a copyright footer.
    Only the first block of date rows is read.
    """
    header: list[str] | None = None
    rows: list[list[str]] = []
    for line in text.splitlines():
        cells = [c.strip() for c in line.split(",")]
        first = cells[0]
        if len(first) == 8 and first.isdigit():
            rows.append(cells)
        elif rows:
            break  # end of the first data block
        elif len(cells) > 1 and first == "":
            header = cells[1:]
    if header is None or not rows:
        raise ValueError("could not find the data block in the Fama-French file")
    df = pd.DataFrame([r[1:1 + len(header)] for r in rows], columns=header,
                      index=pd.to_datetime([r[0] for r in rows], format="%Y%m%d"))
    df = df.apply(pd.to_numeric, errors="coerce") / 100.0
    df.columns = [c.strip() for c in df.columns]
    return df.replace([-99.99 / 100, -999 / 100], np.nan)


def fetch_factors() -> pd.DataFrame:
    """Daily Mkt-RF, SMB, HML, RMW, CMA, RF, MOM (fractions), downloaded from Ken French's library."""
    def one(key: str) -> pd.DataFrame:
        payload = web.get(config.FF_BASE_URL + config.FF_FILES[key], tries=3)
        with zipfile.ZipFile(io.BytesIO(payload)) as z:
            return parse_french_csv(z.read(z.namelist()[0]).decode("latin-1"))

    mom = one("mom")
    mom.columns = ["MOM"]      # the file calls it "Mom" (with padding)
    out = one("ff5").join(mom, how="inner")
    return out[out.index >= pd.Timestamp(config.DATA_START)]


def load_factors() -> pd.DataFrame | None:
    """The stored factors (the vault's, else the local copy, downloaded when due), or None."""
    from engine import download

    vault = store.vault()
    if vault is not None and (vault / FACTORS_FILE).exists():
        return store.read_csv(vault / FACTORS_FILE)
    for problem in download.factors(store.local()):
        log.warning("%s", problem)
    path = store.local() / FACTORS_FILE
    return store.read_csv(path) if path.exists() else None


# --------------------------------------------------------------------------- #
# Everything at once
# --------------------------------------------------------------------------- #
def _on_sessions(s: pd.Series, idx: pd.DatetimeIndex, limit: int = 5) -> pd.Series:
    """``s`` on the sessions ``idx``: a gap of up to ``limit`` sessions repeats the last price, but nothing
    is filled past the last real one, nor before the first."""
    last = s.last_valid_index()
    filled = s.reindex(s.index.union(idx)).ffill(limit=limit).reindex(idx)
    if last is not None:
        filled[filled.index > last] = np.nan
    return filled


def _closes(name: str, tickers: list[str], idx: pd.DatetimeIndex,
            provider: PriceProvider | None) -> tuple[pd.DataFrame, pd.DataFrame | None]:
    """(prices, base) of ``tickers`` on the sessions ``idx`` of calendar ``name`` (MarketData).
    A ticker that cannot be loaded is left out with a warning."""
    prices, base = {}, {}
    own = provider is None
    if provider is None and name in (cal.NYSE, cal.CRYPTO):
        for t, rows in load_daily(name, tickers, idx[-1]).items():
            # An index of a foreign market is a signal only: its long holidays (Golden Week, New Year) are no gaps.
            base[t] = _on_sessions(rows["index"], idx, 10 if t.startswith("^") or "." in t else 5)
            prices[t] = base[t] * store.scale(rows)
    else:
        if provider is None and name == cal.FOREX:
            from engine import forex as fx
            ensure_forex(idx[-1])

            def provider(t, start):
                return fx.closes([t])[t]
        elif provider is None:
            from engine import futures as fut
            provider = fut.vault_close
        for t in tickers:
            try:
                s = provider(t, pd.Timestamp(config.DATA_START))
                prices[t] = _on_sessions(s[s.index <= idx[-1]], idx)
            except Exception as exc:
                log.warning("no price data for %s: %s", t, exc)
        if name == cal.FOREX:
            base = prices                      # official rates: never rescaled
        elif own and name == cal.FUTURES:
            base = {t: _on_sessions(fut.vault_index(t), idx) for t in prices}
    for t in tickers:
        if t not in prices:
            log.warning("no price data for %s, leaving it out", t)
    order = [t for t in tickers if t in prices]
    return (pd.DataFrame(prices, index=idx, columns=order, dtype=float),
            pd.DataFrame(base, index=idx, columns=order, dtype=float) if len(base) == len(order) else None)


def _spreads(name: str, tickers: list[str]) -> dict[str, float]:
    """Half the bid-ask spread (bps) per ticker on calendar ``name``, where one is known."""
    if name == cal.NYSE:
        return half_spreads(tickers)
    if name == cal.FOREX:
        return {t: sum(config.FOREX_HALF_SPREAD_BPS[c] for c in t.split(config.FOREX_SEPARATOR)) for t in tickers}
    if name == cal.FUTURES:
        from engine import futures as fut
        return {t: config.FUTURES_HALF_SPREAD_BPS[fut.parse_ticker(t)[0]] for t in tickers}
    return {}


def load_market(tickers: list[str], now_utc: pd.Timestamp | None = None, provider: PriceProvider | None = None,
                with_factors: bool = True, intraday_tickers: list[str] | None = None,
                universe_loader: Callable | None = None) -> MarketData:
    """MarketData for ``tickers``, on the NYSE calendar, with the other calendars' markets attached
    (module docstring).

    Whatever cannot be loaded is left out with a warning, so only the strategies that need it fail
    (validation: data_coverage): a ticker with no prices, an index, the minute data, the forex
    rates, the futures vault. Only every ticker failing raises.

    Args:
        intraday_tickers: also load minute data for these (engine/intraday.py).
        provider: tests: closes come from this function instead of the files, for every ticker
            (then with zero carry, no rolls and no index unless ``universe_loader`` is given).
    """
    groups: dict[str, list[str]] = {cal.NYSE: [], cal.CRYPTO: [], cal.FOREX: [], cal.FUTURES: []}
    index_names: set[str] = set()
    for t in sorted(set(tickers) | set(intraday_tickers or [])):
        if uni.is_universe(t):
            index_names.add(t)
        else:
            groups[cal.calendar_of_ticker(t)].append(t)
    real = provider is None
    factors = load_factors() if with_factors else None
    markets: dict[str, MarketData] = {}
    for name, mine in groups.items():
        if name != cal.NYSE and not mine:
            continue
        clock_end = cal.last_completed_session(now_utc, name)
        end, data_error, carry, carry_error, rolls = clock_end, None, None, None, None
        if real and name == cal.FUTURES:
            from engine import futures as fut
            if fut.available():
                end = min(end, fut.last_date() or end)    # the vault is only as new as its last top-up
            else:
                data_error = (f"futures data not found in {fut.data_dir()}: futures prices come from the owner's "
                              "private data vault (repo backpapers-data); set BACKPAPERS_VAULT_DIR to its folder")
                log.warning("%s", data_error)
        elif real:
            end = market_end(name, now_utc)
        if end < clock_end:
            log.warning("%s data runs through %s (last completed session: %s)", name, f"{end:%Y-%m-%d}",
                        f"{clock_end:%Y-%m-%d}")
        idx = cal.sessions(config.DATA_START, end, name)
        prices, base = _closes(name, mine, idx, provider)
        rf, spreads, bars = 0.0, {}, None
        if real and name != cal.FOREX:
            bars = daily_bars.of_market(name, idx[-1])
        if real:
            from engine import forex as fx
            ensure_forex(idx[-1])
            rf = fx.cash_rate(idx) / config.CALENDARS[name]["periods_per_year"]
            spreads = _spreads(name, mine)
        if real and name == cal.FOREX and prices.shape[1]:
            try:
                carry = fx.carry_frame(list(prices.columns), idx)
            except Exception as exc:           # forex strategies then fail data_coverage
                log.warning("forex interest rates unavailable: %s", exc)
                carry_error = f"interest rates for the rollover could not be loaded: {exc}"
        if real and name == cal.FUTURES and prices.shape[1]:
            carry = fut.carry_frame(list(prices.columns), idx)
            rolls = fut.roll_frame(list(prices.columns), idx)
        intraday = None
        wanted = [t for t in (intraday_tickers or []) if t in mine]
        if wanted and name != cal.FUTURES:     # futures have daily settlements only
            from engine import intraday as intra
            try:
                intraday = intra.load(sorted(set(wanted)), idx[-1], calendar=name)
            except Exception as exc:
                log.warning("intraday data unavailable (%s): %s", name, exc)
        markets[name] = make_market(prices, rf, factors, intraday, name, carry=carry, rolls=rolls, base=base,
                                    spreads=spreads, bars=bars)
        markets[name].carry_error, markets[name].data_error = carry_error, data_error
        markets[name].clock_end = clock_end
    if tickers and not index_names and all(m.prices.shape[1] == 0 and m.data_error is None for m in markets.values()):
        raise RuntimeError(f"no price data could be loaded for any ticker ({', '.join(sorted(set(tickers)))})")
    nyse = markets[cal.NYSE]
    nyse.crypto, nyse.forex, nyse.futures = (markets.get(n) for n in (cal.CRYPTO, cal.FOREX, cal.FUTURES))
    loader = universe_loader or (uni.load if real else None)
    for n in sorted(index_names) if loader is not None else []:
        try:
            nyse.universes[n] = loader(n, nyse.prices.index)
            if real:
                nyse.spreads |= half_spreads(list(nyse.universes[n].prices.columns))
        except Exception as exc:               # strategies using the index then fail data_coverage
            log.warning("index universe %s unavailable: %s", n, exc)
    return nyse
