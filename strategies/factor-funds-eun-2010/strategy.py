"""Mean-variance mix of local size, value and momentum factor funds.

Paper: Eun, C. S., Lai, S., de Roon, F. A. and Zhang, Z. (2010), "International
Diversification with Factor Funds", Management Science.
doi:10.1287/mnsc.1100.1191

Rules (meta.json "rules"):
1. Define six factor funds, each long one ETF and short another in equal
   amounts: US size = IWM minus SPY; US value = IWD minus IWF; US momentum =
   MTUM minus SPY; international size = SCZ minus EFA; international value =
   EFV minus EFG; international momentum = IMTM minus EFA.
2. At each month-end, take the last adjusted close of each calendar month for
   all ten ETFs and compute the last 30 monthly simple returns (31 month-end
   closes, including the current one).
3. Each factor fund's monthly return is the long ETF's return minus the short
   ETF's return.
4. Compute the 6-element vector of mean monthly factor returns and their 6x6
   sample covariance matrix over those 30 months.
5. Find the non-negative factor weights that maximise the portfolio's mean
   divided by its standard deviation (the long-only tangency portfolio of the
   factor funds), and scale them to sum to 1.
6. If no factor fund has a positive mean return over the window, hold no
   positions until the next month-end.
7. Convert to ETF weights: each factor weight w adds +w to its long ETF and -w
   to its short ETF; net the positions in SPY and EFA, which appear in several
   factor funds. Gross exposure is therefore at most 200% of NAV.
8. Hold until the next month-end; uninvested capital stays in cash.

Implementation notes
* Month-end closes are the last available close of each calendar month in the
  window; the decision date's close is the current month-end. (On the engine's
  forced initial decision, which is not a month-end, the latest close stands in
  for it.)
* If any of the ten ETFs has fewer than 31 month-end closes, hold nothing.
* The long-only tangency portfolio is found exactly by enumerating the 63
  non-empty subsets of the factor funds. On each subset, solve S y = mu and
  keep solutions with all y positive; the one with the highest squared Sharpe
  ratio (mu'y) is optimal. A ridge of 1e-10 is added to the diagonal of S.
* lookback = 660 sessions (more than 31 months) always contains 31 month-ends.
* Gross exposure is rescaled to 2 only if floating-point error pushes it above.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

# (long ETF, short ETF) for each factor fund
FACTORS = [
    ("IWM", "SPY"),   # US size
    ("IWD", "IWF"),   # US value
    ("MTUM", "SPY"),  # US momentum
    ("SCZ", "EFA"),   # international size
    ("EFV", "EFG"),   # international value
    ("IMTM", "EFA"),  # international momentum
]
RETURN_MONTHS = 30
RIDGE = 1e-10
MAX_GROSS = 2.0


def tangency_weights(mu: np.ndarray, cov: np.ndarray) -> np.ndarray | None:
    """Long-only maximum-Sharpe weights summing to 1, or None if there are none."""
    n = len(mu)
    if float(mu.max()) <= 0.0:
        return None
    ridged = cov + RIDGE * np.eye(n)
    best_score = 0.0
    best: np.ndarray | None = None
    for mask in range(1, 2 ** n):
        idx = [i for i in range(n) if (mask >> i) & 1]
        y = np.linalg.solve(ridged[np.ix_(idx, idx)], mu[idx])
        if not np.all(y > 0.0):
            continue
        score = float(mu[idx] @ y)
        if score > best_score:
            full = np.zeros(n)
            full[idx] = y
            best_score = score
            best = full
    if best is None:
        return None
    return best / best.sum()


class Strategy(BaseStrategy):
    universe = ["SPY", "IWM", "IWD", "IWF", "MTUM", "EFA", "SCZ", "EFV", "EFG", "IMTM"]
    rebalance = "M"
    lookback = 660

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        flat = {t: 0.0 for t in self.universe}

        month_end = prices[self.universe].groupby(prices.index.to_period("M")).last()
        closes = month_end.iloc[-(RETURN_MONTHS + 1):]
        if len(closes) < RETURN_MONTHS + 1 or bool(closes.isna().any().any()):
            return flat

        returns = (closes / closes.shift(1) - 1.0).iloc[1:]
        factor_returns = np.column_stack(
            [(returns[long] - returns[short]).to_numpy() for long, short in FACTORS]
        )
        mu = factor_returns.mean(axis=0)
        cov = np.cov(factor_returns, rowvar=False, ddof=1)

        factor_weights = tangency_weights(mu, cov)
        if factor_weights is None:
            return flat

        target = dict(flat)
        for (long, short), w in zip(FACTORS, factor_weights):
            target[long] += float(w)
            target[short] -= float(w)

        gross = sum(abs(w) for w in target.values())
        if gross > MAX_GROSS:
            scale = MAX_GROSS / gross * (1.0 - 1e-12)
            target = {t: w * scale for t, w in target.items()}
        return target
