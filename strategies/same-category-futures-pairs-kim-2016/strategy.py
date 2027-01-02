"""Same-category futures cointegration pairs trading.

Paper: Kim, B., Choi, H. S. and Kim, S. (2016), "A Study on Pairs Trading
Performance in Global Futures Markets", Korean Management Science Review 33(4),
1-15. doi:10.7737/kmsr.2016.33.4.001

Rules (meta.json "rules"):
1. Markets and categories: currencies (6A, 6B, 6C, 6E, 6J, 6N, 6S); equity
   indices (ES, NQ, RTY, YM); interest rates (ZT, ZF, ZN, ZB); energy (CL, BZ,
   HO, RB, NG); metals (GC, SI, HG, PL, PA); livestock (LE, HE, GF); agriculture
   (ZC, ZS, ZW, ZM, ZL); softs (KT, YO, CJ, TT). All are futures (=F tickers). A
   candidate pair is any two markets of the same category, never two from
   different categories.
2. Pairs are chosen once for each calendar year Y, from a formation window made
   of all sessions of years Y-2 and Y-1, and stay fixed for all of year Y. A
   market is eligible only if it has at least 100 daily prices in each of the two
   formation years. Each pair uses the dates on which both markets have a price.
3. Each market's series is a price index built by compounding its daily futures
   returns, set to 100 on the pair's first formation date and carried forward
   into year Y on the same base. Over the formation window, fit an orthogonal
   (total least squares) regression P1 = a + h*P2, where P1 is the market listed
   first in rule 1. The spread is S = P1 - a - h*P2. Pairs with h <= 0 are
   discarded.
4. Cointegration test on the formation-window spread: augmented Dickey-Fuller
   regression of the change in S on a constant, the lagged S and p lagged
   changes. p is chosen from 0 to 12 by the Schwarz Bayesian criterion. The pair
   passes if the t-statistic on lagged S is at or below -3.44.
5. The maximum divergence period of a passing pair is the longest run of
   consecutive formation sessions with S on the same side of zero. Keep pairs
   where it is 100 sessions or fewer. Take the five with the shortest period
   (ties: the more negative test statistic). If fewer than five qualify, trade
   only those. WTI and Brent count as different underlyings.
6. On every session t of year Y, compute S with the fixed a and h, and a 10-day
   exponential moving average E of S (smoothing 2/11, started on the first
   formation date). A sell turn occurs on t if E rose on each of the three
   sessions t-3, t-2 and t-1 and fell on t. A buy turn occurs if E fell on those
   three sessions and rose on t.
7. Let sigma(t) be the standard deviation of S over the last 504 sessions up to
   and including t. A flat pair sells the spread (short P1, long h units of P2)
   on a sell turn if S(t) >= +3*sigma(t). It buys the spread (long P1, short h
   units of P2) on a buy turn if S(t) <= -3*sigma(t). The trade executes at the
   next session's close.
8. Signal exit: a long spread is closed on a sell turn and a short spread on a
   buy turn, whatever the spread's level. The pair may open the opposite side on
   the same day only if the entry condition of rule 7 is also met.
9. Stop-loss: using S and sigma from the entry signal day, close a long spread
   when S(t) <= S_entry - 1*sigma_entry, and a short spread when
   S(t) >= S_entry + 1*sigma_entry.
10. Time exit: a position with no other exit signal is closed after 30 sessions,
    whatever its profit or loss.
11. Fixed-fraction sizing: each trade risks 4% of NAV for a one-sigma adverse
    move. On the entry signal day t, a long spread has weight
    +0.04*P1(t)/sigma(t) in the first market and -0.04*h*P2(t)/sigma(t) in the
    second. A short spread has the opposite signs. These weights are fixed until
    the trade closes.
12. The portfolio is the sum of the legs of all open pairs, netted by market. If
    the sum of absolute weights exceeds 2, all weights are scaled down
    proportionally to 2. On days when no pair opens or closes, make no change.
    Capital not in positions stays in cash.
13. Each calendar year starts afresh: on the first session of a new year, any
    position left from the previous year's pairs is closed and signals are
    followed only for the new year's pairs.

Implementation notes
* Stateless: every call rebuilds the year's pair selection and replays the daily
  signals from the first session of year Y to find the open trades.
* The return-compounded index is 100 * price / price on the pair's first
  formation date (back-adjusted prices keep every return). A non-positive price
  counts as missing.
* ADF lags are compared on a common sample (the first 12 changes dropped); the
  chosen lag is then re-estimated on all the observations it allows.
* "Sessions" for the EMA, the turns and the 504-session sigma are the pair's
  common dates. Sigma is the sample standard deviation and needs at least 200 of
  them. A day without both prices gives no signal for that pair.
* The 30 sessions are counted as engine sessions from the entry signal day.
* The stop is checked on daily closes only (a close-based stop).
* Exits are evaluated before entries. A pair that closes and reopens on the same
  day counts as a change, and the book is re-sent with the new weights.
* If nothing is held but trades are open (the first decision of a backtest), the
  open book is sent.
* lookback = 760 sessions covers years Y-2, Y-1 and all of Y.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

CATEGORIES = (
    ("6A=F", "6B=F", "6C=F", "6E=F", "6J=F", "6N=F", "6S=F"),
    ("ES=F", "NQ=F", "RTY=F", "YM=F"),
    ("ZT=F", "ZF=F", "ZN=F", "ZB=F"),
    ("CL=F", "BZ=F", "HO=F", "RB=F", "NG=F"),
    ("GC=F", "SI=F", "HG=F", "PL=F", "PA=F"),
    ("LE=F", "HE=F", "GF=F"),
    ("ZC=F", "ZS=F", "ZW=F", "ZM=F", "ZL=F"),
    ("KT=F", "YO=F", "CJ=F", "TT=F"),
)
TICKERS = [ticker for group in CATEGORIES for ticker in group]

MIN_PRICES_PER_YEAR = 100
INDEX_BASE = 100.0
MAX_ADF_LAG = 12
ADF_CRITICAL = -3.44
MAX_DIVERGENCE = 100
MAX_PAIRS = 5
EMA_ALPHA = 2.0 / 11.0
TURN_RUN = 3
SIGMA_WINDOW = 504
SIGMA_MIN = 200
ENTRY_SIGMAS = 3.0
STOP_SIGMAS = 1.0
MAX_HOLD = 30
RISK_FRACTION = 0.04
MAX_GROSS = 2.0


def _longest_run(spread: np.ndarray) -> int:
    """Longest run of consecutive observations on the same side of zero."""
    side = np.sign(spread)
    breaks = np.flatnonzero(side[1:] != side[:-1])
    edges = np.concatenate(([-1], breaks, [len(side) - 1]))
    return int(np.diff(edges).max())


def _adf_design(spread: np.ndarray, change: np.ndarray, lag: int, first: int) -> tuple[np.ndarray, np.ndarray]:
    """Regressors (constant, lagged level, ``lag`` lagged changes) and target from change ``first``."""
    end = len(change)
    columns = [np.ones(end - first), spread[first:end]]
    columns += [change[first - i:end - i] for i in range(1, lag + 1)]
    return np.column_stack(columns), change[first:]


def _adf_statistic(spread: np.ndarray) -> float | None:
    """ADF t-statistic on the lagged level, with the lag chosen by the Schwarz criterion."""
    change = np.diff(spread)
    n = len(change) - MAX_ADF_LAG
    if n <= MAX_ADF_LAG + 2:
        return None
    x, y = _adf_design(spread, change, MAX_ADF_LAG, MAX_ADF_LAG)
    q, r = np.linalg.qr(x)
    if np.any(np.abs(np.diag(r)) < 1e-10):
        return None
    qy = q.T @ y
    residual = y - q @ qy
    full_ssr = float(residual @ residual)
    best_lag, best_sbc = 0, math.inf
    for lag in range(MAX_ADF_LAG + 1):
        k = lag + 2
        ssr = full_ssr + float(qy[k:] @ qy[k:])
        if ssr <= 0.0:
            return None
        sbc = n * math.log(ssr / n) + k * math.log(n)
        if sbc < best_sbc:
            best_lag, best_sbc = lag, sbc

    x, y = _adf_design(spread, change, best_lag, best_lag)
    q, r = np.linalg.qr(x)
    coef = np.linalg.solve(r, q.T @ y)
    residual = y - x @ coef
    variance = float(residual @ residual) / (len(y) - x.shape[1])
    r_inv = np.linalg.inv(r)
    error = math.sqrt(variance * float(r_inv[1] @ r_inv[1]))
    if error <= 0.0:
        return None
    return float(coef[1]) / error


def _select_pairs(values: np.ndarray, years: np.ndarray, year: int) -> list[tuple[int, int, float, float, int]]:
    """The year's pairs as (column 1, column 2, a, h, first formation row)."""
    finite = np.isfinite(values)
    first_year = years == year - 2
    second_year = years == year - 1
    formation = first_year | second_year
    eligible = ((finite[first_year].sum(axis=0) >= MIN_PRICES_PER_YEAR)
                & (finite[second_year].sum(axis=0) >= MIN_PRICES_PER_YEAR))

    candidates = []
    for group in CATEGORIES:
        columns = [TICKERS.index(ticker) for ticker in group]
        for position, i in enumerate(columns):
            for j in columns[position + 1:]:
                if not (eligible[i] and eligible[j]):
                    continue
                rows = np.flatnonzero(formation & finite[:, i] & finite[:, j])
                if len(rows) < 2:
                    continue
                x1 = INDEX_BASE * values[rows, i] / values[rows[0], i]
                x2 = INDEX_BASE * values[rows, j] / values[rows[0], j]
                d1 = x1 - x1.mean()
                d2 = x2 - x2.mean()
                v1 = float(d1 @ d1) / (len(rows) - 1)
                v2 = float(d2 @ d2) / (len(rows) - 1)
                cov = float(d1 @ d2) / (len(rows) - 1)
                if cov <= 0.0:
                    continue
                h = (v1 - v2 + math.sqrt((v1 - v2) ** 2 + 4.0 * cov ** 2)) / (2.0 * cov)
                a = float(x1.mean()) - h * float(x2.mean())
                spread = x1 - a - h * x2
                run = _longest_run(spread)
                if run > MAX_DIVERGENCE:
                    continue
                statistic = _adf_statistic(spread)
                if statistic is None or not statistic <= ADF_CRITICAL:
                    continue
                candidates.append((run, statistic, (i, j, a, h, int(rows[0]))))

    candidates.sort(key=lambda item: (item[0], item[1]))
    return [pair for _, _, pair in candidates[:MAX_PAIRS]]


def _replay(values: np.ndarray, pair: tuple[int, int, float, float, int],
            year_start: int) -> tuple[tuple[int, int, float, float, float, float] | None, bool]:
    """Follow one pair through year Y.

    Returns the open trade (side, entry row, entry spread, entry sigma, weight 1,
    weight 2) or None, and whether the pair opened or closed on the last row.
    """
    i, j, a, h, first_row = pair
    rows = np.flatnonzero(np.isfinite(values[:, i]) & np.isfinite(values[:, j]))
    rows = rows[rows >= first_row]
    x1 = INDEX_BASE * values[rows, i] / values[first_row, i]
    x2 = INDEX_BASE * values[rows, j] / values[first_row, j]
    spread = x1 - a - h * x2
    series = pd.Series(spread)
    ema = series.ewm(alpha=EMA_ALPHA, adjust=False).mean().to_numpy()
    sigma = series.rolling(SIGMA_WINDOW, min_periods=SIGMA_MIN).std().to_numpy()
    step = np.diff(ema)  # step[k - 1] is the change of E on observation k

    last_row = len(values) - 1
    trade = None
    changed_today = False
    for k in range(int(np.searchsorted(rows, year_start)), len(rows)):
        row = int(rows[k])
        sell_turn = buy_turn = False
        if k >= TURN_RUN + 1:
            before = step[k - TURN_RUN - 1:k - 1]
            now = step[k - 1]
            sell_turn = bool(now < 0.0 and np.all(before > 0.0))
            buy_turn = bool(now > 0.0 and np.all(before < 0.0))
        level = float(spread[k])
        changed = False

        if trade is not None:
            side, entry_row, entry_level, entry_sigma = trade[:4]
            signal_exit = sell_turn if side > 0 else buy_turn
            # side * move is the spread's gain since entry
            stopped = side * (level - entry_level) <= -STOP_SIGMAS * entry_sigma
            expired = row - entry_row >= MAX_HOLD
            if signal_exit or stopped or expired:
                trade = None
                changed = True

        scale = float(sigma[k])
        if trade is None and math.isfinite(scale) and scale > 0.0:
            side = 0
            if sell_turn and level >= ENTRY_SIGMAS * scale:
                side = -1
            elif buy_turn and level <= -ENTRY_SIGMAS * scale:
                side = 1
            if side != 0:
                units = side * RISK_FRACTION / scale
                trade = (side, row, level, scale, units * float(x1[k]), -units * h * float(x2[k]))
                changed = True

        if row == last_row:
            changed_today = changed
    return trade, changed_today


class Strategy(BaseStrategy):
    universe = list(TICKERS)
    rebalance = "D"
    lookback = 760

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        raw = prices[TICKERS].to_numpy(dtype=float)
        values = np.where(raw > 0.0, raw, np.nan)
        years = prices.index.year.to_numpy()
        year = int(ctx.date.year)
        year_start = int(np.searchsorted(years, year))
        first_session_of_year = year_start == len(prices) - 1

        target = {ticker: 0.0 for ticker in TICKERS}
        any_open = False
        any_change = False
        for pair in _select_pairs(values, years, year):
            trade, changed = _replay(values, pair, year_start)
            any_change = any_change or changed
            if trade is not None:
                any_open = True
                target[TICKERS[pair[0]]] += trade[4]
                target[TICKERS[pair[1]]] += trade[5]

        missing_book = any_open and not ctx.holdings
        if not (first_session_of_year or any_change or missing_book):
            return None

        gross = sum(abs(weight) for weight in target.values())
        if gross > MAX_GROSS:
            shrink = MAX_GROSS / gross * (1.0 - 1e-12)
            target = {ticker: weight * shrink for ticker, weight in target.items()}
        return {ticker: float(weight) for ticker, weight in target.items()}
