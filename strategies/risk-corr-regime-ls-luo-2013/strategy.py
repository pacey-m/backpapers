"""Long/short asset classes by risk and correlation regime.

Paper: Luo, Y., Wang, S. and Jussa, J. (report dated 2013, posted to arXiv in
2025), "Dynamic allocation: extremes, tail dependence, and regime Shifts",
Deutsche Bank Markets Research, Portfolios Under Construction.
arXiv:2506.12587. doi:10.48550/arxiv.2506.12587

Rules (meta.json "rules"):
1. Decide on the last session of each month, using only data up to and including
   that day.
2. Build the daily returns of a reference global portfolio from URTH (weight
   50%), AGG (40%) and GSG (10%), with the weights reset every day.
3. Risk measure: the exponentially weighted volatility of the reference
   portfolio's daily returns, with variance v(t) = 0.94 * v(t-1) + 0.06 * r(t)^2
   (zero mean), started from the mean squared return of the first 63 returns in
   the history window.
4. Correlation measure: with the same 0.94 recursion (same initialisation, zero
   mean), estimate the variances and covariances of the daily returns of URTH,
   AGG and GSG. For each day, the weighted average correlation is the sum over
   the three pairs of w_i*w_j*cov_ij divided by the sum over the three pairs of
   w_i*w_j*sd_i*sd_j, with w = 0.5, 0.4, 0.1.
5. The risk state is HIGH if the latest risk measure is strictly above the median
   of its last 504 daily values (including today), otherwise LOW.
6. The correlation state is HIGH if the latest weighted average correlation is
   strictly above the median of its last 504 daily values (including today),
   otherwise LOW.
7. High risk and high correlation: long EEM, HYG and EMB (+1/3 each); short GOVT
   and IEF (-1/2 each).
8. High risk and low correlation: long GSG, EMB and GLD (+1/3 each); short EFA,
   IWB and RWO (-1/3 each).
9. Low risk and high correlation: long RWO, IWM and IWB (+1/3 each); short GOVT
   and IEF (-1/2 each).
10. Low risk and low correlation: long RWO, GLD and EEM (+1/3 each); short IWB
    and GSG (-1/2 each).
11. The long side totals +100% of NAV and the short side -100%. All other
    instruments, including URTH and AGG, have zero weight. Positions are held
    until the next month-end decision.

Implementation notes
* Returns are daily simple returns on the dates where URTH, AGG and GSG all have
  prices.
* The recursions run over the whole history window passed in. They are seeded
  with the mean of the first 63 squared returns (or cross products) and updated
  from the first return onward.
* If fewer than 504 values of the measures are available, all weights are zero.
* lookback = 700 sessions leaves enough history for the 504-value medians.
* The engine's forced initial decision is treated like any other.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

SIGNAL = ["URTH", "AGG", "GSG"]
SIGNAL_WEIGHTS = [0.5, 0.4, 0.1]
PAIRS = [(0, 1), (0, 2), (1, 2)]
DECAY = 0.94
INIT_RETURNS = 63
MEDIAN_WINDOW = 504

THIRD = 1.0 / 3.0
HALF = 0.5

# (risk is high, correlation is high) -> target weights of the traded assets
REGIMES: dict[tuple[bool, bool], dict[str, float]] = {
    (True, True): {
        "EEM": THIRD, "HYG": THIRD, "EMB": THIRD,
        "GOVT": -HALF, "IEF": -HALF,
    },
    (True, False): {
        "GSG": THIRD, "EMB": THIRD, "GLD": THIRD,
        "EFA": -THIRD, "IWB": -THIRD, "RWO": -THIRD,
    },
    (False, True): {
        "RWO": THIRD, "IWM": THIRD, "IWB": THIRD,
        "GOVT": -HALF, "IEF": -HALF,
    },
    (False, False): {
        "RWO": THIRD, "GLD": THIRD, "EEM": THIRD,
        "IWB": -HALF, "GSG": -HALF,
    },
}


def _ewma(x: np.ndarray) -> np.ndarray:
    """v(t) = DECAY * v(t-1) + (1 - DECAY) * x(t), seeded with the first 63 values' mean."""
    seeded = np.concatenate([[x[:INIT_RETURNS].mean()], x])
    smoothed = pd.Series(seeded).ewm(alpha=1.0 - DECAY, adjust=False).mean()
    return smoothed.to_numpy()[1:]


def _is_high(measure: np.ndarray) -> bool:
    """True if the latest value is strictly above the median of the last 504."""
    recent = measure[-MEDIAN_WINDOW:]
    return bool(recent[-1] > np.median(recent))


class Strategy(BaseStrategy):
    universe = [
        "IWB", "IWM", "EFA", "EEM", "RWO", "GOVT", "HYG",
        "IEF", "EMB", "GSG", "GLD", "URTH", "AGG",
    ]
    rebalance = "M"
    lookback = 700

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        target = {t: 0.0 for t in self.universe}

        signal = prices[SIGNAL].dropna()
        returns = signal.pct_change().iloc[1:].to_numpy()
        if len(returns) < MEDIAN_WINDOW:
            return target

        portfolio = returns @ np.array(SIGNAL_WEIGHTS)
        risk = np.sqrt(_ewma(portfolio ** 2))

        variances = [_ewma(returns[:, i] ** 2) for i in range(len(SIGNAL))]
        numerator = np.zeros(len(returns))
        denominator = np.zeros(len(returns))
        for i, j in PAIRS:
            pair_weight = SIGNAL_WEIGHTS[i] * SIGNAL_WEIGHTS[j]
            numerator += pair_weight * _ewma(returns[:, i] * returns[:, j])
            denominator += pair_weight * np.sqrt(variances[i] * variances[j])
        if not np.all(denominator[-MEDIAN_WINDOW:] > 0.0):
            return target
        correlation = numerator[-MEDIAN_WINDOW:] / denominator[-MEDIAN_WINDOW:]

        target.update(REGIMES[(_is_high(risk), _is_high(correlation))])
        return target
