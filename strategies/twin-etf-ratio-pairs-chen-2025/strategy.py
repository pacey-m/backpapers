"""Thirty fixed ETF pairs: price-ratio reversion with a monthly stationarity check.

Paper: Chen, K. and Alexiou, C. (2025), "Cointegration-based pairs trading:
identifying and exploiting similar exchange-traded funds", Journal of Asset
Management 26, 464-488. doi:10.1057/s41260-025-00416-0

Rules (meta.json "rules"):
1. Use 30 fixed pairs, written as ETF1/ETF2: SPY/IVV, XLE/VDE, XLK/VGT, XLF/VFH,
   SLV/GLD, TLT/IEF, XLB/VAW, XLU/VPU, QQQ/XLK, IYR/VNQ, XLV/VHT, XLY/VCR,
   XLP/VDC, IWM/VTWO, EFA/VEA, LQD/VCIT, HYG/JNK, IEMG/VWO, IEF/SHY, BND/AGG,
   VTI/SCHB, IWB/VV, XME/PICK, XBI/IBB, FTEC/XLK, VO/IJH, MTUM/QUAL, XRT/IYC,
   VEU/IEFA, EMB/PCY.
2. For each pair and each session, the price ratio is R = adjusted close of ETF1
   divided by adjusted close of ETF2.
3. Once a month, test each pair's ratio for stationarity on the 252 daily ratios
   (12 months) ending on the last session of the previous month. Run an augmented
   Dickey-Fuller regression of the daily change in R on a constant, the previous
   day's R and one lagged change. The pair is eligible for the whole current
   month if the t-statistic on the previous day's R is below -2.87. A pair with
   fewer than 252 observations is not eligible.
4. Eligibility is decided afresh every month, so a pair that failed can trade
   again after it passes a later test. When a pair is not eligible, close any
   open trade in it on the first session of that month and open no new trade.
5. Each session, compute z = (today's R minus the mean of R) divided by the
   standard deviation of R, both over the last 252 sessions including today, with
   the standard deviation dividing by 252.
6. If an eligible pair has no open trade and z > 2, short ETF1 and buy ETF2. If
   z < -2, buy ETF1 and short ETF2.
7. Close a trade that is short ETF1 on the first session with z <= 0.75. Close a
   trade that is long ETF1 on the first session with z >= -0.5. There is no
   stop-loss and no maximum holding period. If on the closing day z is already
   beyond the opposite entry threshold, open the opposite trade at once.
8. Both legs of a trade have the same number of shares. Each pair has a fixed
   slot of 1/30 of NAV. At entry the number of shares is N = slot / (P1 + P2),
   using the closes on the signal day, and N is kept until the trade closes. So
   each leg's weight on a later day is plus or minus (1/30) x that ETF's current
   close / (P1 + P2 at entry). Weights of a ticker used in several pairs are
   added together. Slots without a trade stay in cash.
9. Signals are evaluated daily on closing prices and executed by the engine at
   the next session's close. On days when no pair opens or closes a trade, make
   no change to the portfolio.

Implementation notes
* Each pair's state is rebuilt on every call by walking all history from its
  first date, starting flat (expanding = True), so no state is kept between calls
  and the engine's per-ticker entry prices (shared between pairs) are not used.
* The test window for a month is the 252 ratios ending on the last session of the
  previous month, which gives 250 regression observations and 247 degrees of
  freedom. The OLS with a constant is solved in closed form on demeaned data.
* A missing price or a zero or undefined standard deviation gives no new signal:
  an open trade is kept unless the pair is not eligible.
* The full weight vector is returned when any pair's state differs from the
  previous session, or when trades are open but nothing is held (the first
  decision of the backtest). Otherwise the return value is None.
* The number of shares is held against a constant NAV of 1, on adjusted prices.
* Gross exposure is scaled down only if it would exceed the engine limit of 2.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

PAIRS = [
    ("SPY", "IVV"), ("XLE", "VDE"), ("XLK", "VGT"), ("XLF", "VFH"), ("SLV", "GLD"),
    ("TLT", "IEF"), ("XLB", "VAW"), ("XLU", "VPU"), ("QQQ", "XLK"), ("IYR", "VNQ"),
    ("XLV", "VHT"), ("XLY", "VCR"), ("XLP", "VDC"), ("IWM", "VTWO"), ("EFA", "VEA"),
    ("LQD", "VCIT"), ("HYG", "JNK"), ("IEMG", "VWO"), ("IEF", "SHY"), ("BND", "AGG"),
    ("VTI", "SCHB"), ("IWB", "VV"), ("XME", "PICK"), ("XBI", "IBB"), ("FTEC", "XLK"),
    ("VO", "IJH"), ("MTUM", "QUAL"), ("XRT", "IYC"), ("VEU", "IEFA"), ("EMB", "PCY"),
]
WINDOW = 252          # sessions for both the stationarity test and the z-score
ADF_CRITICAL = -2.87  # 5% critical value, regression with a constant
ENTRY_Z = 2.0
EXIT_SHORT_Z = 0.75   # close a trade that is short ETF1 when z <= this
EXIT_LONG_Z = -0.5    # close a trade that is long ETF1 when z >= this
SLOT = 1.0 / len(PAIRS)
MAX_GROSS = 2.0


def adf_passes(window: np.ndarray) -> np.ndarray:
    """ADF test (constant, one lagged change) on each column of a window of ratios."""
    change = np.diff(window, axis=0)
    y = change[1:]
    level = window[1:-1]
    lagged = change[:-1]
    y = y - y.mean(axis=0)
    level = level - level.mean(axis=0)
    lagged = lagged - lagged.mean(axis=0)

    s11 = (level * level).sum(axis=0)
    s22 = (lagged * lagged).sum(axis=0)
    s12 = (level * lagged).sum(axis=0)
    s1y = (level * y).sum(axis=0)
    s2y = (lagged * y).sum(axis=0)
    with np.errstate(divide="ignore", invalid="ignore"):
        det = s11 * s22 - s12 * s12
        beta = (s22 * s1y - s12 * s2y) / det
        gamma = (s11 * s2y - s12 * s1y) / det
        residual = y - beta * level - gamma * lagged
        variance = (residual * residual).sum(axis=0) / (len(y) - 3)
        t_stat = beta / np.sqrt(variance * s22 / det)
    return np.isfinite(t_stat) & (t_stat < ADF_CRITICAL)


class Strategy(BaseStrategy):
    universe = [
        "SPY", "IVV", "XLE", "VDE", "XLK", "VGT", "XLF", "VFH", "SLV", "GLD",
        "TLT", "IEF", "XLB", "VAW", "XLU", "VPU", "QQQ", "IYR", "VNQ", "XLV",
        "VHT", "XLY", "VCR", "XLP", "VDC", "IWM", "VTWO", "EFA", "VEA", "LQD",
        "VCIT", "HYG", "JNK", "IEMG", "VWO", "SHY", "BND", "AGG", "VTI", "SCHB",
        "IWB", "VV", "XME", "PICK", "XBI", "IBB", "FTEC", "VO", "IJH", "MTUM",
        "QUAL", "XRT", "IYC", "VEU", "IEFA", "EMB", "PCY",
    ]
    rebalance = "D"
    lookback = 275  # 252 ratios to the previous month-end plus the current month
    expanding = True

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        closes = prices[self.universe]
        values = closes.to_numpy(dtype=float)
        first = np.array([self.universe.index(a) for a, _ in PAIRS])
        second = np.array([self.universe.index(b) for _, b in PAIRS])
        with np.errstate(divide="ignore", invalid="ignore"):
            ratio = values[:, first] / values[:, second]
        n_rows = len(ratio)

        # Eligibility: the test at each month-end applies to the whole next month.
        month = prices.index.year.to_numpy() * 12 + prices.index.month.to_numpy()
        month_ends = np.flatnonzero(np.diff(month))
        next_ends = np.append(month_ends[1:], n_rows - 1)
        eligible = np.zeros(ratio.shape, dtype=bool)
        for end, next_end in zip(month_ends, next_ends):
            if end + 1 >= WINDOW:
                eligible[end + 1:next_end + 1] = adf_passes(ratio[end + 1 - WINDOW:end + 1])

        rolling = pd.DataFrame(ratio).rolling(WINDOW, min_periods=WINDOW)
        mean = rolling.mean().to_numpy()
        std = rolling.std(ddof=0).to_numpy()
        with np.errstate(divide="ignore", invalid="ignore"):
            z = np.where(std > 0.0, (ratio - mean) / std, np.nan)

        # Walk the history: +1 = long ETF1 / short ETF2, -1 = short ETF1 / long ETF2.
        state = np.zeros(len(PAIRS), dtype=int)
        previous = state.copy()
        entry_sum = np.ones(len(PAIRS))  # P1 + P2 on the signal day
        for row in range(WINDOW - 1, n_rows):
            previous = state.copy()
            today = z[row]
            closing = ((state == -1) & (today <= EXIT_SHORT_Z)) | ((state == 1) & (today >= EXIT_LONG_Z))
            state[closing | ~eligible[row]] = 0
            flat = (state == 0) & eligible[row]
            open_short = flat & (today > ENTRY_Z)
            open_long = flat & (today < -ENTRY_Z)
            state[open_short] = -1
            state[open_long] = 1
            opened = open_short | open_long
            entry_sum[opened] = values[row, first[opened]] + values[row, second[opened]]

        changed = bool(np.any(state != previous))
        not_yet_invested = not ctx.holdings and bool(np.any(state != 0))
        if not (changed or not_yet_invested):
            return None

        close = closes.ffill().iloc[-1].to_numpy(dtype=float)
        target = np.zeros(len(self.universe))
        for pair in np.flatnonzero(state):
            shares = state[pair] * SLOT / entry_sum[pair]
            target[first[pair]] += shares * close[first[pair]]
            target[second[pair]] -= shares * close[second[pair]]

        gross = float(np.abs(target).sum())
        if gross > MAX_GROSS:
            target = target * (MAX_GROSS / gross)
        return {ticker: float(weight) for ticker, weight in zip(self.universe, target)}
