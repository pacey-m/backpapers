"""Market data: adjusted closes, the T-bill rate and Fama-French factors.

Sources (all free)
------------------
* Prices: Yahoo Finance via ``yfinance`` with ``auto_adjust=True`` (closes are
  adjusted for splits and dividends, so close-to-close returns are total
  returns). One parquet file per ticker in ``data/cache/``.
* Cash rate: zero by default (config.RISK_FREE_TICKER is None). If set to
  ``^IRX`` (13-week T-bill yield, percent per year), it is converted to a
  daily simple return ``IRX / 100 / 252``, forward-filled onto sessions and
  lagged one session (day d accrues at the yield known at the close of d-1).
* Factors: Ken French daily FF5 (2x3) + daily momentum, converted from percent
  to fractions. Cached as ``data/cache/ff_factors.parquet``, refreshed weekly.

Caching rule: a ticker is re-downloaded (full history from config.DATA_START,
because dividend adjustments change past closes) when its cache ends before the
last completed NYSE session, or when ``refresh=True``. A ticker is downloaded
at most once per process.

Providers
---------
A *price provider* is any callable ``provider(ticker, start) -> pd.Series`` of
closes indexed by date. :func:`yahoo_close` is the default. Tests pass a
synthetic provider, or skip this module and build :class:`MarketData`
directly with :func:`make_market`.

Intraday strategies additionally get 1-minute bars (Alpaca for US stocks and
ETFs, engine/alpaca.py; Coinbase for crypto, engine/coinbase.py; both turned into
bars by engine/intraday.py) through ``load_market(..., intraday_tickers=...)``.

Two calendars
-------------
Crypto pairs ("BTC-USD", see calendar.is_crypto) trade every day, so they get
their own :class:`MarketData` on the crypto calendar (every UTC day), attached
to the NYSE one as ``market.crypto``. ``market.for_universe(universe)`` returns
the one a strategy runs on. Yahoo's daily crypto bars are UTC days, so the
close of day D is the price at 24:00 UTC.
"""
from __future__ import annotations

import io
import logging
import time
import urllib.request
import zipfile
from dataclasses import dataclass
from typing import Callable

import numpy as np
import pandas as pd

from engine import calendar as cal
from engine import config

log = logging.getLogger(__name__)

PriceProvider = Callable[[str, pd.Timestamp], pd.Series]

_FETCHED_THIS_PROCESS: set[str] = set()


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
        rf:       daily simple cash return per session (same index; zero by default).
        cal:      calendar_frame for the same sessions (Context flags).
        end:      last completed session (last row of ``prices``).
        factors:  daily Fama-French factors (fractions) or None if unavailable.
        intraday: minute data for intraday strategies (engine.intraday.IntradayData)
                  or None when no intraday strategy needs it or it could not be loaded.
        calendar: "nyse" or "crypto" (config.CALENDARS).
        crypto:   the crypto-calendar MarketData loaded alongside an NYSE one (or None).
    """

    prices: pd.DataFrame
    rf: pd.Series
    cal: pd.DataFrame
    end: pd.Timestamp
    factors: pd.DataFrame | None = None
    intraday: object | None = None
    calendar: str = "nyse"
    crypto: "MarketData | None" = None

    @property
    def spec(self) -> dict:
        """This calendar's settings (config.CALENDARS): periods_per_year, cost_bps, borrow rates, benchmark_id."""
        return config.CALENDARS[self.calendar]

    @property
    def periods_per_year(self) -> int:
        return int(self.spec["periods_per_year"])

    def for_universe(self, universe) -> "MarketData":
        """The market a strategy trading ``universe`` runs on: this one or its crypto companion.

        Raises MarketError if the universe mixes calendars or that market was not loaded.
        """
        try:
            name = cal.calendar_of(universe)
        except ValueError as exc:
            raise MarketError(str(exc)) from exc
        if name == self.calendar:
            return self
        if name == cal.CRYPTO and self.crypto is not None:
            return self.crypto
        raise MarketError(f"no {name} market data was loaded for {list(universe)}")


def make_market(prices: pd.DataFrame, rf: pd.Series | float = 0.0, factors: pd.DataFrame | None = None,
                intraday=None, calendar: str = cal.NYSE, crypto: MarketData | None = None) -> MarketData:
    """Build MarketData from in-memory data (used by tests and by load_market).

    ``prices`` must be indexed by sessions of ``calendar``. ``rf`` may be a scalar daily rate.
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
    return MarketData(prices=prices, rf=rf.rename("rf"), cal=frame.loc[idx], end=idx[-1], factors=factors,
                      intraday=intraday, calendar=calendar, crypto=crypto)


# --------------------------------------------------------------------------- #
# Yahoo provider
# --------------------------------------------------------------------------- #
def yahoo_close(ticker: str, start: pd.Timestamp, retries: int = 3) -> pd.Series:
    """Download adjusted daily closes for one ticker from Yahoo Finance.

    Handles the usual yfinance quirks: MultiIndex columns, empty frames,
    tz-aware indexes and transient errors (retried with backoff).
    Raises RuntimeError if nothing usable comes back.
    """
    import yfinance as yf  # imported lazily so tests never need it

    last_err: Exception | None = None
    for attempt in range(retries):
        try:
            df = yf.download(ticker, start=pd.Timestamp(start).strftime("%Y-%m-%d"), auto_adjust=True,
                             progress=False, threads=False, actions=False)
            if df is not None and not df.empty:
                if isinstance(df.columns, pd.MultiIndex):
                    lvl0 = df.columns.get_level_values(0)
                    df = df.xs("Close", axis=1, level=0) if "Close" in lvl0 else df.droplevel(1, axis=1)
                close = df[ticker] if ticker in df.columns else df["Close"] if "Close" in df.columns else df.iloc[:, 0]
                close = pd.to_numeric(close, errors="coerce").dropna()
                if not close.empty:
                    idx = pd.DatetimeIndex(close.index)
                    if idx.tz is not None:
                        idx = idx.tz_localize(None)
                    close.index = idx.normalize().astype("datetime64[ns]")
                    close = close[~close.index.duplicated(keep="last")].sort_index()
                    return close.astype(float).rename(ticker)
            last_err = RuntimeError("empty response")
        except Exception as exc:  # network / parsing errors: retry
            last_err = exc
        time.sleep(2 * (attempt + 1))
    raise RuntimeError(f"Yahoo download failed for {ticker}: {last_err}")


def _cache_path(ticker: str):
    safe = "".join(c if c.isalnum() or c in "-_." else "_" for c in ticker)
    return config.CACHE_DIR / f"{safe}.parquet"


def load_close(ticker: str, end: pd.Timestamp, provider: PriceProvider = yahoo_close,
               refresh: bool = False) -> pd.Series:
    """Closes for one ticker through ``end`` (cached; see module docstring)."""
    path = _cache_path(ticker)
    start = pd.Timestamp(config.DATA_START)
    cached: pd.Series | None = None
    if path.exists():
        cached = pd.read_parquet(path).iloc[:, 0].rename(ticker)
    stale = cached is None or cached.index.max() < end or refresh
    if stale and ticker not in _FETCHED_THIS_PROCESS:
        try:
            # Keep only completed sessions, so an intraday partial bar is never cached.
            fresh = provider(ticker, start)
            fresh = fresh[fresh.index <= end]
            config.CACHE_DIR.mkdir(parents=True, exist_ok=True)
            fresh.to_frame(ticker).to_parquet(path)
            cached = fresh
        except Exception as exc:
            if cached is None:
                raise
            log.warning("using stale cache for %s: %s", ticker, exc)
        _FETCHED_THIS_PROCESS.add(ticker)
    assert cached is not None
    return cached[cached.index <= end]


def load_risk_free(sessions: pd.DatetimeIndex, provider: PriceProvider = yahoo_close,
                   refresh: bool = False, periods_per_year: int = config.TRADING_DAYS) -> pd.Series:
    """Daily simple return earned by cash on session d (close d-1 to close d).

    Zero when config.RISK_FREE_TICKER is None (the default). Otherwise it is the
    ^IRX yield known at the *previous* session's close, / 100 / periods_per_year
    (forward-filled), so cash never accrues at a yield published only at d's
    close. The first session uses its own yield (there is no earlier one).
    """
    if config.RISK_FREE_TICKER is None:   # cash earns nothing (the default, see config)
        return pd.Series(0.0, index=sessions, name="rf")
    irx = load_close(config.RISK_FREE_TICKER, sessions[-1], provider, refresh)
    daily = irx / 100.0 / periods_per_year
    on_session = daily.reindex(daily.index.union(sessions)).ffill().reindex(sessions)
    return on_session.shift(1).bfill().rename("rf")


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


def _download_french(fname: str) -> pd.DataFrame:
    req = urllib.request.Request(config.FF_BASE_URL + fname, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=60) as resp:
        payload = resp.read()
    with zipfile.ZipFile(io.BytesIO(payload)) as z:
        text = z.read(z.namelist()[0]).decode("latin-1")
    return parse_french_csv(text)


def load_factors(refresh: bool = False) -> pd.DataFrame | None:
    """Daily Mkt-RF, SMB, HML, RMW, CMA, RF, MOM (fractions), or None if unavailable.

    Cached in data/cache/ff_factors.parquet and refreshed every FF_REFRESH_DAYS.
    """
    path = config.CACHE_DIR / "ff_factors.parquet"
    if path.exists() and not refresh:
        age_days = (time.time() - path.stat().st_mtime) / 86400
        if age_days < config.FF_REFRESH_DAYS:
            return pd.read_parquet(path)
    try:
        ff5 = _download_french(config.FF_FILES["ff5"])
        mom = _download_french(config.FF_FILES["mom"])
        mom.columns = ["MOM"]  # the file calls it "Mom" (with padding)
        out = ff5.join(mom, how="inner")
        config.CACHE_DIR.mkdir(parents=True, exist_ok=True)
        out.to_parquet(path)
        return out
    except Exception as exc:
        log.warning("Fama-French download failed: %s", exc)
        return pd.read_parquet(path) if path.exists() else None


# --------------------------------------------------------------------------- #
# Everything at once
# --------------------------------------------------------------------------- #
def _price_frame(tickers: list[str], idx: pd.DatetimeIndex, provider: PriceProvider,
                 refresh: bool) -> tuple[pd.DataFrame, list[str]]:
    """Closes for ``tickers`` aligned on ``idx`` (one calendar's sessions). Returns (prices, failed tickers).

    The rules of :func:`load_market` (gap filling, stale tickers, common end) apply.
    """
    end = idx[-1]
    cols, last_dates, failed = {}, {}, []
    for t in sorted(set(tickers)):
        try:
            s = load_close(t, end, provider, refresh)
        except Exception as exc:
            log.warning("no price data for %s, leaving it out: %s", t, exc)
            failed.append(t)
            continue
        last = s.last_valid_index()
        filled = s.reindex(s.index.union(idx)).ffill(limit=5).reindex(idx)
        if last is not None:
            filled[filled.index > last] = np.nan
            last_dates[t] = last
        cols[t] = filled
    alive = {t: d for t, d in last_dates.items() if d >= idx[max(0, len(idx) - 11)]}
    common_end = min(alive.values()) if alive else end
    if common_end < end:
        lagging = sorted(t for t, d in alive.items() if d < end)
        log.warning("latest close missing for %s; using data through %s", lagging, f"{common_end:%Y-%m-%d}")
        idx = idx[idx <= common_end]
    return pd.DataFrame(cols, index=idx).reindex(idx), failed


def load_market(tickers: list[str], now_utc: pd.Timestamp | None = None,
                provider: PriceProvider = yahoo_close, refresh: bool = False,
                with_factors: bool = True, intraday_tickers: list[str] | None = None) -> MarketData:
    """Download/cache all tickers and return MarketData through the last completed session.

    The result is on the NYSE calendar. Crypto pairs (calendar.is_crypto) go into
    a second MarketData on the crypto calendar (every UTC day, through the last
    completed UTC day), returned as ``.crypto`` (None if there are none).

    ``intraday_tickers`` (the universes of intraday strategies) also get minute
    data (engine/intraday.py: Alpaca for stocks and ETFs, Coinbase for crypto).
    If that fails, ``intraday`` is None with a warning and only the intraday
    strategies fail (data_coverage).

    Prices are aligned on sessions from DATA_START. A small gap (a missing Yahoo
    row inside a ticker's history) is forward-filled for up to 5 sessions; rows
    before a ticker's first price stay NaN so validation can flag them.

    Nothing is forward-filled past a ticker's last real price. If Yahoo has not
    yet published the latest close for some ticker (lag of <= 10 sessions), the
    whole market is cut back to the last session every such ticker has, so the
    ledger never records a fake 0% day; the next run catches up. A ticker more
    than 10 sessions stale is treated as dead: it keeps NaNs at the end and
    validation (data_coverage) fails the strategies that use it.

    A ticker that cannot be downloaded and has no cache (a typo, a delisted
    fund) is left out of ``prices`` with a warning, so only the strategies that
    use it fail (data_coverage: "no price data was downloaded"). Only the
    risk-free ticker, or every ticker failing, raises.
    """
    groups: dict[str, list[str]] = {cal.NYSE: [], cal.CRYPTO: []}
    for t in sorted(set(tickers) | set(intraday_tickers or [])):
        groups[cal.CRYPTO if cal.is_crypto(t) else cal.NYSE].append(t)
    factors = load_factors(refresh) if with_factors else None
    markets: dict[str, MarketData] = {}
    failed_all: list[str] = []
    for name in (cal.NYSE, cal.CRYPTO):
        if name == cal.CRYPTO and not groups[name]:
            continue
        end = cal.last_completed_session(now_utc, name)
        idx = cal.sessions(config.DATA_START, end, name)
        prices, failed = _price_frame(groups[name], idx, provider, refresh)
        failed_all += failed
        periods = int(config.CALENDARS[name]["periods_per_year"])
        rf = load_risk_free(prices.index, provider, refresh, periods)
        intraday = None
        wanted = [t for t in (intraday_tickers or []) if (cal.is_crypto(t) == (name == cal.CRYPTO))]
        if wanted:
            from engine import intraday as intra   # only intraday strategies need it
            try:
                intraday = intra.load(sorted(set(wanted)), prices.index[-1], calendar=name)
            except Exception as exc:
                log.warning("intraday data unavailable (%s): %s", name, exc)
        markets[name] = make_market(prices, rf, factors, intraday, name)
    if failed_all and all(m.prices.shape[1] == 0 for m in markets.values()):
        raise RuntimeError(f"no price data could be loaded for any ticker ({', '.join(failed_all)})")
    nyse = markets[cal.NYSE]
    nyse.crypto = markets.get(cal.CRYPTO)
    return nyse
