"""Liquidity risk beta long-short (price-only proxy).

Paper: Pástor, Ľ. and Stambaugh, R. F. (2003), "Liquidity Risk and Expected
Stock Returns", Journal of Political Economy 111(3), 642-685.
doi:10.3386/w8462

Rules (meta.json "rules"):
1. On the last session of each month, take the daily adjusted closes of the
   current S&P 500 members, using at most the last 500 sessions up to and
   including that date. Compute daily simple returns. The daily market return
   used for liquidity is the equal-weighted mean return of the members with data
   that day, and a stock's excess return is its return minus that mean.
2. Use only calendar months for which all sessions are inside the window (drop
   the partial first month); the current month counts as complete.
3. For each month t and each stock with at least 15 usable day pairs in that
   month, run by ordinary least squares: excess return on day d+1 = theta +
   phi * raw return on day d + gamma * sign(excess return on day d) + error,
   with both days d and d+1 inside month t. Volume is not used.
4. The aggregate liquidity level L(t) is the cross-sectional mean of gamma over
   stocks, after clipping gamma at its 1st and 99th cross-sectional percentiles
   for that month. A lower (more negative) L means stronger reversals, hence
   lower liquidity.
5. Liquidity innovations are the residuals u(t) of an ordinary least squares
   regression over the window's months of L(t) - L(t-1) on a constant,
   L(t-1) - L(t-2) and L(t-1). This uses every month for which all terms exist.
6. Monthly returns are computed from month-end closes. The control factors are
   MKT = SPY monthly return, SMB = IWM return minus SPY return, and HML = IWD
   return minus IWF return. No risk-free rate is subtracted.
7. For each current member with monthly returns in all months that have an
   innovation (at least 18 months), regress its monthly return on a constant,
   u(t), MKT, SMB and HML. The coefficient on u(t) is its liquidity beta.
8. Rank the eligible stocks by liquidity beta. Go long the top decile (highest
   betas) and short the bottom decile (lowest betas), with decile size equal to
   the number of eligible stocks divided by 10, rounded down.
9. Weights are equal within each side: the longs total +100% of NAV and the
   shorts total -100% (gross 200%). SPY, IWM, IWD and IWF always have weight 0.
   If fewer than 18 innovations or fewer than 50 eligible stocks are available,
   hold nothing.
10. Positions are reset to these target weights every month.

Implementation notes
* The first calendar month in the window is always treated as partial: it has no
  liquidity estimate, but its last close is the base for the next month's return.
* The engine's forced initial decision is not a month-end; the month to date is
  treated as the current, complete month.
* Missing prices are never forward-filled. A month-end close is the close on the
  month's last session, so a stock without it has no return for the two months
  that use it.
* A stock-month whose regression is rank-deficient (for example a constant sign)
  is skipped.
* Ties in liquidity beta are ordered by ticker.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

WINDOW = 500
CONTROLS = ["SPY", "IWM", "IWD", "IWF"]
MIN_PAIRS = 15
CLIP_QUANTILES = [0.01, 0.99]
MIN_INNOVATIONS = 18
MIN_STOCKS = 50
DECILES = 10


def liquidity_level(returns: np.ndarray, excess: np.ndarray) -> float:
    """L(t) from one month of daily returns (rows are days, columns stocks)."""
    usable = np.isfinite(excess[:-1]) & np.isfinite(excess[1:])
    gammas = []
    for j in np.flatnonzero(usable.sum(axis=0) >= MIN_PAIRS):
        rows = usable[:, j]
        design = np.column_stack([
            np.ones(int(rows.sum())),
            returns[:-1, j][rows],
            np.sign(excess[:-1, j][rows]),
        ])
        coef, _, rank, _ = np.linalg.lstsq(design, excess[1:, j][rows], rcond=None)
        if rank == design.shape[1]:
            gammas.append(coef[2])
    if not gammas:
        return float("nan")
    values = np.array(gammas)
    low, high = np.quantile(values, CLIP_QUANTILES)
    return float(np.clip(values, low, high).mean())


class Strategy(BaseStrategy):
    universe = ["SP500", "SPY", "IWM", "IWD", "IWF"]
    rebalance = "M"
    lookback = WINDOW

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        window = prices.iloc[-WINDOW:]
        stocks = sorted(t for t in window.columns if t not in CONTROLS)
        if len(stocks) < MIN_STOCKS:
            return {}

        # Daily returns, and returns in excess of the equal-weighted member mean.
        closes = window[stocks]
        daily = closes / closes.shift(1) - 1.0
        excess = daily.sub(daily.mean(axis=1), axis=0)
        daily_values = daily.to_numpy(dtype=float)
        excess_values = excess.to_numpy(dtype=float)

        # Monthly liquidity level, dropping the first month of the window.
        months = window.index.to_period("M")
        levels = {}
        for month in months.unique()[1:]:
            rows = months == month
            levels[month] = liquidity_level(daily_values[rows], excess_values[rows])
        level = pd.Series(levels, dtype=float)

        # Liquidity innovations.
        change = level.diff()
        terms = pd.DataFrame({
            "change": change,
            "lag_change": change.shift(1),
            "lag_level": level.shift(1),
        }).dropna()
        if len(terms) < MIN_INNOVATIONS:
            return {}
        ar_design = np.column_stack([
            np.ones(len(terms)),
            terms["lag_change"].to_numpy(),
            terms["lag_level"].to_numpy(),
        ])
        target = terms["change"].to_numpy()
        ar_coef = np.linalg.lstsq(ar_design, target, rcond=None)[0]
        innovations = target - ar_design @ ar_coef

        # Monthly returns over exactly the months that have an innovation.
        last_session = ~months.duplicated(keep="last")
        month_end = window.loc[last_session].set_axis(months[last_session], axis=0)
        monthly = month_end / month_end.shift(1) - 1.0
        sample = monthly.loc[terms.index]

        design = np.column_stack([
            np.ones(len(sample)),
            innovations,
            sample["SPY"].to_numpy(),                             # MKT
            (sample["IWM"] - sample["SPY"]).to_numpy(),           # SMB
            (sample["IWD"] - sample["IWF"]).to_numpy(),           # HML
        ])
        if not np.isfinite(design).all():
            return {}

        eligible = sample[stocks].dropna(axis=1)
        if eligible.shape[1] < MIN_STOCKS:
            return {}
        coefs = np.linalg.lstsq(design, eligible.to_numpy(dtype=float), rcond=None)[0]
        betas = pd.Series(coefs[1], index=eligible.columns)

        ranked = betas.sort_index().sort_values(kind="stable")
        size = len(ranked) // DECILES
        target_weights = {t: -1.0 / size for t in ranked.index[:size]}
        target_weights.update({t: 1.0 / size for t in ranked.index[-size:]})
        return target_weights
