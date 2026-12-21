"""Forex data: daily prices from the ECB and interest rates for the rollover (carry).

Pairs
-----
A pair is written ``BASE_QUOTE`` (``"EUR_USD"``): its price is the number of QUOTE
units one BASE unit buys (1.08 US dollars per euro). Long EUR_USD earns when the
euro rises against the dollar. config.FOREX_PAIRS lists the tradable pairs: every
pair of two G10 currencies in market convention (EUR_USD, USD_JPY, EUR_GBP, ...).

Daily prices (free, no keys)
----------------------------
The ECB publishes euro reference rates for about 30 currencies each TARGET business
day around 16:00 Frankfurt time, measured at about 14:15 (config.ECB_RATES_URL: the
full history since 1999 in one small file). A pair is the cross of two euro rates:
``price(BASE_QUOTE) = rate(QUOTE) / rate(BASE)`` with ``rate(EUR) = 1``. A weekday
without a rate (a TARGET holiday such as Christmas) repeats the previous one in
engine/data.py (forward fill, at most 5 sessions). The file is cached in
``data/cache/forex/ecb.parquet`` and fetched again once a newer weekday is due.

Carry (the rollover)
--------------------
Holding a pair overnight earns the base currency's interest rate and pays the
quote currency's, like a forward. :func:`carry_frame` gives, for every session
and pair, the annual rate difference ``r(BASE) - r(QUOTE)`` (a fraction) known at
that session's close. engine/backtest.py credits a position held from close d-1
to close d with ``weight * carry[d-1] / 260`` and charges the broker's markup
(config.FOREX_FINANCING_SPREAD_BPS) on its absolute weight. Strategies see the
same numbers as ``ctx.carry``.

Rates come from FRED (config.FOREX_RATE_SERIES, percent a year). A daily series'
value for day d counts from the next day; a monthly average (OECD) for month M from
the first day of month M + 2, by when it has certainly been published. So no rate is
ever used before it was known, and published history is never revised by it. The
latest value is carried forward (a warning is logged once a series is over 120 days
old). Cached in ``data/cache/forex/rates.parquet``, refreshed daily.
"""
from __future__ import annotations

import io
import logging
import time
import urllib.error
import urllib.request
import zipfile

import numpy as np
import pandas as pd

from engine import calendar as cal
from engine import config

log = logging.getLogger(__name__)

CACHE = config.CACHE_DIR / "forex"
_MEMO: dict[str, pd.DataFrame] = {}


class ForexError(RuntimeError):
    """A forex pair or rate could not be loaded (message says why)."""


def split_pair(pair: str) -> tuple[str, str]:
    """``"EUR_USD"`` -> ``("EUR", "USD")``. Raises ForexError for an unsupported pair."""
    if pair not in config.FOREX_PAIRS:
        currencies = ", ".join(config.FOREX_CURRENCIES)
        raise ForexError(f"{pair!r} is not a supported currency pair: use two of {currencies} in market "
                         f"order, base first (e.g. EUR_USD, USD_JPY, EUR_GBP; config.FOREX_PAIRS)")
    base, quote = pair.split(config.FOREX_SEPARATOR)
    return base, quote


# --------------------------------------------------------------------------- #
# downloads
# --------------------------------------------------------------------------- #
FRED_PAUSE_S = 2.0            # between FRED series: it refuses (403) bursts of quick requests
FRED_RETRY_S = 2 * 3600      # after a failed FRED download, use the cached rates this long before asking again


def _get(url: str, retries: int = 3) -> bytes:
    """GET with retries. FRED leaves requests with a browser-like user agent ("Mozilla/5.0 ...")
    hanging (since about 2026-12-18; it answers plain agents at once), hence a plain one."""
    last: Exception | None = None
    for attempt in range(retries):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "backpapers-engine/1.0"})
            with urllib.request.urlopen(req, timeout=30) as resp:
                return resp.read()
        except Exception as exc:   # network errors: retry with backoff (longer when refused: FRED throttles bursts)
            last = exc
            refused = isinstance(exc, urllib.error.HTTPError) and exc.code in (403, 429)
            time.sleep((10 if refused else 2) * (attempt + 1))
    raise ForexError(f"download failed for {url}: {last}")


def parse_ecb(payload: bytes) -> pd.DataFrame:
    """The ECB history zip -> DataFrame (date x currency) of units per euro, EUR = 1, G10 columns only."""
    with zipfile.ZipFile(io.BytesIO(payload)) as z:
        df = pd.read_csv(z.open(z.namelist()[0]))
    df = df.loc[:, ~df.columns.str.startswith("Unnamed")]
    df["Date"] = pd.to_datetime(df["Date"])
    df = df.set_index("Date").sort_index()
    df.index.name = None
    out = df.reindex(columns=[c for c in config.FOREX_CURRENCIES if c != "EUR"]).apply(pd.to_numeric, errors="coerce")
    out.insert(0, "EUR", 1.0)
    return out.where(out > 0).astype(float)


def ecb_rates(end: pd.Timestamp | None = None, refresh: bool = False) -> pd.DataFrame:
    """Euro reference rates (date x currency), cached; downloaded again when a newer weekday is due.

    ``end`` is the last completed forex session (defaults to now). A download error
    falls back to the cache with a warning; with no cache it raises ForexError.
    """
    if "ecb" in _MEMO and not refresh:
        return _MEMO["ecb"]
    path = CACHE / "ecb.parquet"
    end = cal.last_completed_session(calendar=cal.FOREX) if end is None else pd.Timestamp(end)
    cached = pd.read_parquet(path) if path.exists() else None
    if cached is None or refresh or cached.index.max() < end:
        try:
            fresh = parse_ecb(_get(config.ECB_RATES_URL))
            CACHE.mkdir(parents=True, exist_ok=True)
            fresh.to_parquet(path)
            cached = fresh
        except Exception as exc:
            if cached is None:
                raise ForexError(f"ECB reference rates unavailable: {exc}") from exc
            log.warning("using cached ECB rates: %s", exc)
    _MEMO["ecb"] = cached
    return cached


def pair_prices(rates: pd.DataFrame, pair: str) -> pd.Series:
    """Daily price of ``pair`` (QUOTE per BASE) from euro rates; NaN where either rate is missing."""
    base, quote = split_pair(pair)
    return (rates[quote] / rates[base]).dropna().rename(pair)


def ecb_close(pair: str, start: pd.Timestamp) -> pd.Series:
    """Price provider for engine/data.py: daily closes of ``pair`` from ``start`` (ECB crosses)."""
    s = pair_prices(ecb_rates(), pair)
    return s[s.index >= pd.Timestamp(start)]


# --------------------------------------------------------------------------- #
# interest rates and carry
# --------------------------------------------------------------------------- #
def parse_fred(text: str) -> pd.Series:
    """A FRED graph CSV (date, value) -> Series in percent, missing values ('.') dropped."""
    df = pd.read_csv(io.StringIO(text))
    s = pd.to_numeric(df.iloc[:, 1], errors="coerce")
    s.index = pd.to_datetime(df.iloc[:, 0])
    return s.dropna().astype(float)


def effective_rates(raw: dict[str, pd.Series], freqs: dict[str, str], days: pd.DatetimeIndex) -> pd.DataFrame:
    """Percent rates per currency on calendar ``days``, each value used only once it was known.

    Daily series: the value for day d applies from d + 1. Monthly series (dated
    the first of the month, the month's average): from the first day of month + 2.
    Carried forward; NaN before a series' first usable value.
    """
    out = {}
    for ccy, s in raw.items():
        s = s.sort_index()
        if freqs[ccy] == "M":
            when = (s.index.to_period("M") + 2).to_timestamp()
        else:
            when = s.index + pd.Timedelta(days=1)
        known = pd.Series(s.to_numpy(float), index=when)
        known = known[~known.index.duplicated(keep="last")]
        out[ccy] = known.reindex(known.index.union(days)).ffill().reindex(days)
    return pd.DataFrame(out, index=days)


def load_rates(refresh: bool = False) -> tuple[dict[str, pd.Series], dict[str, str]]:
    """Raw FRED series per currency (percent) and their frequencies; cached for a day."""
    path = CACHE / "rates.parquet"
    freqs = {c: f for c, (_, f) in config.FOREX_RATE_SERIES.items()}
    if path.exists() and not refresh and (time.time() - path.stat().st_mtime) < 20 * 3600:
        df = pd.read_parquet(path)
        return {c: df[c].dropna() for c in df.columns}, freqs
    failed_marker = CACHE / "rates.failed"
    if path.exists() and failed_marker.exists() and (time.time() - failed_marker.stat().st_mtime) < FRED_RETRY_S:
        df = pd.read_parquet(path)       # FRED failed a moment ago: do not wait for it again
        return {c: df[c].dropna() for c in df.columns}, freqs
    raw, errors = {}, []
    for k, (ccy, (sid, _)) in enumerate(config.FOREX_RATE_SERIES.items()):
        try:
            if k:
                time.sleep(FRED_PAUSE_S)
            raw[ccy] = parse_fred(_get(config.FRED_CSV_URL + sid).decode("utf-8"))
        except Exception as exc:
            errors.append(f"{ccy} ({sid}): {exc}")
            break                        # FRED is down or blocking: the other series would fail the same way
    if errors:
        CACHE.mkdir(parents=True, exist_ok=True)
        failed_marker.touch()
        if path.exists():
            log.warning("using cached interest rates: %s", "; ".join(errors)[:300])
            df = pd.read_parquet(path)
            return {c: df[c].dropna() for c in df.columns}, freqs
        raise ForexError("interest rates unavailable from FRED: " + "; ".join(errors)[:300])
    CACHE.mkdir(parents=True, exist_ok=True)
    pd.DataFrame(raw).to_parquet(path)
    failed_marker.unlink(missing_ok=True)
    return raw, freqs


def prefetch_daily() -> str | None:
    """Download the daily forex data (ECB rates, FRED interest rates) now. Returns None when both
    are usable (fresh or from the cache), else the reason. Used by the pipeline in the parent
    process so a data outage is not mistaken for slow strategy code (2026-12-18..20: about 50
    forex strategies each lost 30 minutes to validation timeouts)."""
    try:
        ecb_rates()
        load_rates()
    except Exception as exc:
        return str(exc)[:300]
    return None


def carry_frame(pairs: list[str], sessions: pd.DatetimeIndex, rates: pd.DataFrame | None = None,
                refresh: bool = False) -> pd.DataFrame:
    """Annual carry ``r(BASE) - r(QUOTE)`` (fraction) per session and pair, known at that session.

    ``rates`` (percent per currency on calendar days, as :func:`effective_rates`
    returns) defaults to the FRED rates. A pair whose rates are not yet known on a
    session gets 0 there (before 1999 for some series; never inside the backtest).
    """
    if rates is None:
        raw, freqs = load_rates(refresh)
        days = pd.date_range(min(s.index.min() for s in raw.values()), sessions[-1], freq="D")
        rates = effective_rates(raw, freqs, days)
        for ccy, s in raw.items():
            age = (sessions[-1] - s.index.max()).days
            if age > 120:
                log.warning("interest rate for %s (%s) is %d days old; carried forward", ccy,
                            config.FOREX_RATE_SERIES[ccy][0], age)
    r = rates.reindex(rates.index.union(sessions)).ffill().reindex(sessions) / 100.0
    out = {}
    for p in pairs:
        base, quote = split_pair(p)
        out[p] = (r[base] - r[quote]).fillna(0.0)
    return pd.DataFrame(out, index=sessions)


def zero_carry(pairs: list[str], sessions: pd.DatetimeIndex) -> pd.DataFrame:
    """A carry frame of zeros (tests, or pairs on a market built by hand)."""
    return pd.DataFrame(np.zeros((len(sessions), len(pairs))), index=sessions, columns=list(pairs))
