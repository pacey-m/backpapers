"""Bitcoin timing with a yen-yuan-pound dollar trend signal (currency-only variant).

Paper: Bossi, M. A. (2026), "Bitcoin: The Little Rule That Beats the Market",
Zenodo. doi:10.5281/zenodo.24092036

Rules (meta.json "rules"):
1. Compute the dollar price of each currency on every NYSE session:
   JPY = 1 / close(JPY=X), CNY = 1 / close(CNY=X), GBP = close(GBPUSD=X).
   Forward-fill any missing FX value from the previous session.
2. Use basket weights that change by calendar year (JPY, CNY, GBP; sum to 1):
     2015: 0.2188, 0.6751, 0.1061.
     2016: 0.2062, 0.6879, 0.1060.
     2017: 0.1972, 0.6873, 0.1155.
     2018 and 2019: 0.2059, 0.6806, 0.1135.
     2020 and 2021: 0.2288, 0.5776, 0.1936.
     2022: 0.2500, 0.5377, 0.2123.
     2023: 0.2318, 0.5748, 0.1934.
     2024 and 2025: 0.2252, 0.5698, 0.2049.
     2026 and later: 0.2424, 0.5157, 0.2419.
3. Build the basket level I. Start at I = 1 on the first session of the price window.
4. Within a calendar year, I_t = I_r * sum_c w_c * S_c,t / S_c,r, where r is the
   last session of the previous year (or the window start), S_c is the currency's
   dollar price and w_c is the current year's weight.
5. At each change of year, chain-link the basket so the level is continuous, then
   switch to the new year's weights.
6. Short trend z-score: Z_t = (I_t - mean of I over the last 14 sessions) /
   (sample std of I over the same 14 sessions). Window includes t; all 14 required.
7. Smoothed trend: T_t = average of Z over the last 83 sessions (includes t; all
   83 required).
8. Feature z-score: z_t = (T_t - mean of T over the last 252 sessions) /
   (sample std of T over those 252 sessions). All 252 required.
9. Robust scale s: training data are all z values available in the price window
   up to and including the session 21 sessions before the first session of the
   current calendar quarter.
10. s = 1.4826 * median(|z - median(z)|) over the training data. If there are
    fewer than 30 training values, hold no position (GBTC weight 0).
11. If s <= 1e-4, use the sample std of the training z values instead. If that is
    also <= 1e-4, set s = 1.
12. Scaled signal: x_t = z_t / s, with no further centering.
13. Target GBTC weight = tanh(x_t), between -1 (full short) and +1 (full long).
14. JPY=X, CNY=X and GBPUSD=X always have weight 0; the rest stays in cash.
15. Rebalance daily. If |new target - current GBTC weight| <= 0.01, return no change.

Implementation notes
* Sessions in a window that fall before 2015 (only possible early in the
  backtest) use the 2015 weights, the simplest reading since no earlier weights
  are given.
* Leading rows where an FX value is still missing after forward-filling are
  dropped; the window start is then the first fully priced session.
* A zero 14-session standard deviation gives an undefined Z (NaN), which makes
  the dependent T and z undefined; an undefined z_t means GBTC weight 0.
* The first session of the current quarter is the first row of the window that
  falls in ctx.date's calendar quarter; the training cutoff is 21 rows before it.
  No outlier cleaning is applied to the FX data.
* lookback = 700 sessions: z needs 347 rows, plus >= 30 training z values that
  end 21 sessions before the quarter start (up to ~63 sessions back).
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

TRADED = "GBTC"
SIGNALS = ["JPY=X", "CNY=X", "GBPUSD=X"]

# (JPY, CNY, GBP) weights by calendar year
YEAR_WEIGHTS = {
    2015: (0.2188, 0.6751, 0.1061),
    2016: (0.2062, 0.6879, 0.1060),
    2017: (0.1972, 0.6873, 0.1155),
    2018: (0.2059, 0.6806, 0.1135),
    2019: (0.2059, 0.6806, 0.1135),
    2020: (0.2288, 0.5776, 0.1936),
    2021: (0.2288, 0.5776, 0.1936),
    2022: (0.2500, 0.5377, 0.2123),
    2023: (0.2318, 0.5748, 0.1934),
    2024: (0.2252, 0.5698, 0.2049),
    2025: (0.2252, 0.5698, 0.2049),
}
LATER_WEIGHTS = (0.2424, 0.5157, 0.2419)  # 2026 and later

Z_WINDOW = 14
T_WINDOW = 83
FEATURE_WINDOW = 252
TRAIN_GAP = 21
MIN_TRAIN = 30
MAD_FACTOR = 1.4826
SCALE_FLOOR = 1e-4
NO_TRADE_BAND = 0.01


def _year_weights(year: int) -> np.ndarray:
    if year < 2015:
        return np.array(YEAR_WEIGHTS[2015])
    if year >= 2026:
        return np.array(LATER_WEIGHTS)
    return np.array(YEAR_WEIGHTS[year])


def _basket(fx: pd.DataFrame) -> pd.Series:
    """Chain-linked basket level of the currencies' dollar prices, I = 1 at the start."""
    values = fx.to_numpy(dtype=float)
    years = fx.index.year.to_numpy()
    level = np.empty(len(fx))
    ref_pos = 0
    ref_level = 1.0
    for year in pd.unique(years):
        rows = np.flatnonzero(years == year)
        w = _year_weights(int(year))
        rel = values[rows] / values[ref_pos]
        level[rows] = ref_level * (rel @ w)
        ref_pos = int(rows[-1])
        ref_level = float(level[ref_pos])
    return pd.Series(level, index=fx.index)


class Strategy(BaseStrategy):
    universe = ["GBTC", "JPY=X", "CNY=X", "GBPUSD=X"]
    rebalance = "D"
    lookback = 700

    def _target(self, prices: pd.DataFrame, ctx: Context) -> float:
        raw = prices[SIGNALS].ffill()
        fx = pd.DataFrame(
            {
                "JPY": 1.0 / raw["JPY=X"],
                "CNY": 1.0 / raw["CNY=X"],
                "GBP": raw["GBPUSD=X"],
            },
            index=prices.index,
        )
        fx = fx.replace([np.inf, -np.inf], np.nan).dropna()
        if len(fx) < Z_WINDOW + T_WINDOW + FEATURE_WINDOW - 2:
            return 0.0

        level = _basket(fx)
        roll = level.rolling(Z_WINDOW, min_periods=Z_WINDOW)
        z_short = ((level - roll.mean()) / roll.std(ddof=1)).replace([np.inf, -np.inf], np.nan)
        trend = z_short.rolling(T_WINDOW, min_periods=T_WINDOW).mean()
        troll = trend.rolling(FEATURE_WINDOW, min_periods=FEATURE_WINDOW)
        z = ((trend - troll.mean()) / troll.std(ddof=1)).replace([np.inf, -np.inf], np.nan)

        z_now = z.iloc[-1]
        if pd.isna(z_now):
            return 0.0

        quarters = z.index.to_period("Q")
        current_q = pd.Timestamp(ctx.date).to_period("Q")
        in_quarter = np.flatnonzero(quarters == current_q)
        if len(in_quarter) == 0:
            return 0.0
        cutoff = int(in_quarter[0]) - TRAIN_GAP
        if cutoff < 0:
            return 0.0
        train = z.iloc[: cutoff + 1].dropna()
        if len(train) < MIN_TRAIN:
            return 0.0

        med = float(train.median())
        s = MAD_FACTOR * float((train - med).abs().median())
        if not s > SCALE_FLOOR:
            s = float(train.std(ddof=1))
            if not (math.isfinite(s) and s > SCALE_FLOOR):
                s = 1.0

        target = math.tanh(float(z_now) / s)
        return target if math.isfinite(target) else 0.0

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        target = self._target(prices, ctx)
        current = float(ctx.holdings.get(TRADED, 0.0))
        if abs(target - current) <= NO_TRADE_BAND:
            return None
        out = {TRADED: float(target)}
        for t in SIGNALS:
            out[t] = 0.0
        return out
