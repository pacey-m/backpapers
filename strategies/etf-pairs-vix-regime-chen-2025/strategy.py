"""ETF pairs trading with monthly cointegration screening and a VIX regime switch.

Paper: Chen, K. and Alexiou, C. (2025), "Cointegration-based pairs trading:
identifying and exploiting similar exchange-traded funds", Journal of Asset
Management 26, 464-488. doi:10.1057/s41260-025-00416-0

Rules (meta.json "rules"):
1. Universe: the 20 ETFs QQQ, SPY, IWM, VOO, VB, VBK, XLF, KRE, XLK, IJR, IVV,
   EEM, SSO, UWM, TNA, SPXL, MDY, XLI, IWN and TQQQ, giving 190 pairs. In each
   pair ETF1 is the one that comes first in this list. ^VIX is a signal only and
   always has weight 0.
2. Monthly screen: for each calendar month, take the last 200 sessions ending on
   the last session of the previous month. For each of the 190 pairs compute the
   daily ratio of adjusted closes ETF1/ETF2 and run an augmented Dickey-Fuller
   test on it (constant, no trend; number of lagged differences chosen by AIC
   from 0 to 15). A pair passes if its p-value is below 0.05, that is, a test
   statistic below -2.86.
3. Selection: among the passing pairs keep the five with the lowest p-values
   (the most negative test statistics). If fewer than five pass, keep only those.
4. For each selected pair compute the mean and the standard deviation (divisor n)
   of the price ratio over the same 200 sessions. Both stay fixed for the whole
   following month. The daily z-score is (today's ratio minus the mean) divided
   by the standard deviation.
5. Volatility regime: each day compute the 5-session simple moving average of the
   ^VIX close, then its z-score against the mean and standard deviation of all
   values of that average from the start of the data (2015) up to today. If this
   z-score is above 2 the day is in momentum mode, otherwise in mean-reversion
   mode.
6. Entry: on every session, for each pair selected for the current month that has
   no open trade, open a trade if the absolute z-score exceeds 1.65. In
   mean-reversion mode: z above +1.65 means short ETF1 and long ETF2, z below
   -1.65 means long ETF1 and short ETF2. In momentum mode both directions are
   reversed. The mode on the entry day fixes the direction for the life of the
   trade.
7. Exit: close a trade on the first session on which the absolute z-score of its
   pair is below 0.75. An open trade whose pair is not selected again stays open
   until this exit; in each new month its z-score uses the mean and standard
   deviation of its ratio over the 200 sessions of that month's screen. There is
   no stop-loss and no time limit.
8. Sizing: every open trade holds the same number of shares in each leg (one
   long, one short). With N open trades, total gross exposure before netting is
   G = min(0.2 x N, 1.0) of NAV, and each leg gets weight plus or minus
   G x (its ETF's price) / (sum of the prices of all legs of all open trades).
   Legs in the same ETF are netted. Uninvested capital stays in cash. Weights are
   recomputed only on days when a trade opens or closes; on other days the
   positions are left unchanged.

Implementation notes
* The open trades are rebuilt from the price history on every call
  (expanding = True), and nothing is kept between calls. A pair is flat after its
  last session with |z| < 0.75; its open trade, if any, started on the first
  later session with |z| > 1.65 in a month that selected it. So the Dickey-Fuller
  screen is only run for months that can decide whether a trade is open.
* The first month traded is the first one with 200 earlier sessions.
* ADF: lags are chosen by AIC on the common sample left by 15 lags, then the
  regression is re-estimated with that lag on all usable observations. Equal
  statistics are ranked by pair order. A pair whose window has missing prices or
  zero standard deviation is skipped.
* The VIX z-score also uses a standard deviation with divisor n.
* Within a day, exits come first, then entries. A jump from one side of the band
  to the other without |z| < 0.75 leaves the trade open.
* New weights are returned when the set of open trades changes, or when nothing
  is held (which covers the first decision). Sizing uses the decision date's
  adjusted closes.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

ETFS = ["QQQ", "SPY", "IWM", "VOO", "VB", "VBK", "XLF", "KRE", "XLK", "IJR",
        "IVV", "EEM", "SSO", "UWM", "TNA", "SPXL", "MDY", "XLI", "IWN", "TQQQ"]
VIX = "^VIX"
PAIRS = [(i, j) for i in range(len(ETFS)) for j in range(i + 1, len(ETFS))]
FIRST = np.array([i for i, _ in PAIRS])
SECOND = np.array([j for _, j in PAIRS])

WINDOW = 200
MAX_LAG = 15
ADF_CRITICAL = -2.86
MAX_PAIRS = 5
ENTRY_Z = 1.65
EXIT_Z = 0.75
VIX_SMA = 5
VIX_Z = 2.0
GROSS_PER_TRADE = 0.2
MAX_GROSS = 1.0


def _demeaned(columns: list[np.ndarray]) -> np.ndarray:
    """Stack (series, observations) columns and remove each mean (the regression constant)."""
    table = np.stack(columns, axis=2)
    return table - table.mean(axis=1, keepdims=True)


def _adf_statistics(ratios: np.ndarray) -> np.ndarray:
    """ADF t statistic (constant, AIC lag choice) for each row of ``ratios``; NaN if unusable."""
    result = np.full(len(ratios), np.nan)
    usable = np.isfinite(ratios).all(axis=1)
    usable[usable] = ratios[usable].std(axis=1) > 0.0
    if not usable.any():
        return result
    level = ratios[usable]
    # The statistic does not change with location or scale; standardising helps the numerics.
    level = (level - level.mean(axis=1, keepdims=True)) / level.std(axis=1, keepdims=True)
    diff = np.diff(level, axis=1)
    n_diff = diff.shape[1]

    # Lag choice: one QR of [level, lag 1..MAX_LAG, change] gives the residuals of every lag order.
    columns = [level[:, MAX_LAG:-1]]
    columns += [diff[:, MAX_LAG - i:n_diff - i] for i in range(1, MAX_LAG + 1)]
    columns.append(diff[:, MAX_LAG:])
    r = np.linalg.qr(_demeaned(columns), mode="r")
    squares = r[:, :, -1] ** 2
    tail = np.cumsum(squares[:, ::-1], axis=1)[:, ::-1]
    n_common = n_diff - MAX_LAG
    with np.errstate(divide="ignore", invalid="ignore"):
        aic = n_common * np.log(tail[:, 1:] / n_common) + 2.0 * (np.arange(MAX_LAG + 1) + 2)
    best = np.argmin(aic, axis=1)

    # Re-estimate with the chosen lag on all usable observations (level placed last).
    statistics = np.full(len(level), np.nan)
    for lag in np.unique(best):
        k = int(lag)
        rows = best == k
        d = diff[rows]
        columns = [d[:, k - i:n_diff - i] for i in range(1, k + 1)]
        columns += [level[rows, k:-1], d[:, k:]]
        r = np.linalg.qr(_demeaned(columns), mode="r")
        dof = (n_diff - k) - (k + 2)
        with np.errstate(divide="ignore", invalid="ignore"):
            statistics[rows] = np.sign(r[:, k, k]) * r[:, k, k + 1] * np.sqrt(dof) / np.abs(r[:, k + 1, k + 1])
    result[usable] = statistics
    return result


def _select(window: np.ndarray) -> set[int]:
    """The month's pairs from a (WINDOW, pairs) table of ratios."""
    statistics = _adf_statistics(window.T)
    order = np.argsort(statistics, kind="stable")[:MAX_PAIRS]
    return {int(p) for p in order if statistics[p] < ADF_CRITICAL}


def _open_trades(
    pairs: np.ndarray,
    end: int,
    z: np.ndarray,
    ratios: np.ndarray,
    starts: np.ndarray,
    month_of_row: np.ndarray,
    screens: dict[int, set[int]],
) -> dict[int, int]:
    """{pair: entry row} for those of ``pairs`` with a trade open after the first ``end`` rows.

    ``screens`` holds the selections already computed during this call.
    """
    size = np.abs(z[:end, pairs])
    rows = np.arange(end)[:, None]
    last_exit = np.where(size < EXIT_Z, rows, -1).max(axis=0)
    signal = (size > ENTRY_Z) & (rows > last_exit)
    found: dict[int, int] = {}
    for month in np.unique(month_of_row[:end][signal.any(axis=1)]):
        m = int(month)
        start = int(starts[m])
        in_month = signal[start:end][month_of_row[start:end] == m]
        waiting = [int(j) for j in np.flatnonzero(in_month.any(axis=0)) if int(pairs[j]) not in found]
        if not waiting:
            continue
        if m not in screens:
            window = ratios[start - WINDOW:start]
            # Screen all pairs only if one of the pairs in question passes the test at all.
            if not (_adf_statistics(window[:, pairs[waiting]].T) < ADF_CRITICAL).any():
                continue
            screens[m] = _select(window)
        for j in waiting:
            pair = int(pairs[j])
            if pair in screens[m]:
                found[pair] = start + int(np.argmax(in_month[:, j]))
    return found


class Strategy(BaseStrategy):
    universe = ETFS + [VIX]
    rebalance = "D"
    lookback = 260
    expanding = True

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        closes = prices[ETFS].to_numpy(dtype=float)
        n_rows = len(closes)
        if n_rows <= WINDOW:
            return None
        t = n_rows - 1
        ratios = closes[:, FIRST] / closes[:, SECOND]

        month_key = np.asarray(prices.index.year * 12 + prices.index.month)
        starts = np.flatnonzero(np.r_[True, month_key[1:] != month_key[:-1]])
        ends = np.r_[starts[1:], n_rows]
        month_of_row = np.repeat(np.arange(len(starts)), ends - starts)

        # z-score of every pair on every session, with that month's fixed mean and deviation.
        z = np.full(ratios.shape, np.nan)
        for start, end in zip(starts, ends):
            if start < WINDOW:
                continue
            window = ratios[start - WINDOW:start]
            deviation = window.std(axis=0)
            deviation = np.where(deviation > 0.0, deviation, np.nan)
            z[start:end] = (ratios[start:end] - window.mean(axis=0)) / deviation

        screens: dict[int, set[int]] = {}
        month = int(month_of_row[t])
        start = int(starts[month])
        selected: set[int] = set()
        if start >= WINDOW:
            selected = _select(ratios[start - WINDOW:start])
            screens[month] = selected

        # Trades that close or open on the decision date.
        exit_pairs = np.flatnonzero(np.abs(z[t]) < EXIT_Z)
        closing = _open_trades(exit_pairs, t, z, ratios, starts, month_of_row, screens)
        signalled = np.array([p for p in sorted(selected) if abs(z[t, p]) > ENTRY_Z], dtype=int)
        already_open = _open_trades(signalled, t, z, ratios, starts, month_of_row, screens)
        opening = [int(p) for p in signalled if int(p) not in already_open]
        if ctx.holdings and not closing and not opening:
            return None

        before = _open_trades(np.arange(len(PAIRS)), t, z, ratios, starts, month_of_row, screens)
        trades = {pair: entry for pair, entry in before.items() if pair not in closing}
        for pair in opening:
            trades[pair] = t

        target = {ticker: 0.0 for ticker in self.universe}
        if not trades:
            return target

        # Momentum mode by session, from the expanding z-score of the smoothed VIX.
        smooth = prices[VIX].rolling(VIX_SMA).mean()
        vix_z = (smooth - smooth.expanding().mean()) / smooth.expanding().std(ddof=0)
        momentum = (vix_z > VIX_Z).to_numpy()

        close = closes[t]
        gross = min(GROSS_PER_TRADE * len(trades), MAX_GROSS)
        total_price = float(sum(close[FIRST[p]] + close[SECOND[p]] for p in trades))
        for pair, entry in sorted(trades.items()):
            side = float(np.sign(z[entry, pair]))  # +1 = long ETF1 when following the deviation
            if not momentum[entry]:
                side = -side
            i, j = PAIRS[pair]
            target[ETFS[i]] += float(side * gross * close[i] / total_price)
            target[ETFS[j]] -= float(side * gross * close[j] / total_price)
        return target
