"""GARCH volatility timing on Japan, global, Asia ex-Japan and Greater China equities.

Paper: Shen, X., Tsui, A. K. C. and Zhang, Z. (2019), "Volatility Timing in CPF
Investment Funds in Singapore: Do They Outperform Non-CPF Funds?", Risks 7(4), 106.
doi:10.3390/risks7040106

Rules (meta.json "rules"):
1. There are four equal sleeves of 25% of NAV: Japan (EWJ), global (ACWI), Asia
   ex-Japan (AAXJ) and Greater China (MCHI, EWH and EWT, one third of the sleeve
   each, so 1/12 of NAV apiece).
2. The decision is made at every session close (daily). For each sleeve, take the
   last 500 daily log returns up to and including that day. The Greater China
   return on each day is the simple average of the daily log returns of MCHI, EWH
   and EWT.
3. Subtract the sample mean from the 500 returns. Fit a GARCH(1,1) with variance
   targeting: h(t) = (1 - a - b) * V + a * e(t-1)^2 + b * h(t-1), where V is the
   sample variance of the 500 demeaned returns e, and h for the first observation
   equals V.
4. Choose a and b by maximum Gaussian likelihood over a grid: a from 0.02 to 0.20
   in steps of 0.01, b from 0.70 to 0.98 in steps of 0.01, keeping only pairs with
   a + b <= 0.995.
5. Compute the one-step-ahead volatility forecast s = sqrt(h) for the next
   session, and the mean m of the 500 fitted daily volatilities sqrt(h(t)) in the
   window.
6. If s <= m, the sleeve is invested (25% of NAV long in its ETF or ETFs). If
   s > m, the sleeve's weight is zero and that money stays in cash. There is no
   shorting and no leverage, and each sleeve is decided independently.
7. Set target weights on the first decision date. After that, issue new weights
   only on days when at least one sleeve switches between invested and cash;
   otherwise make no change.
8. Each sleeve is expected to be out of the market roughly a third of the time.

Implementation notes
* "Sample variance" is taken with the n - 1 divisor.
* The likelihood is maximised by minimising sum(log h + e^2 / h). All grid pairs
  are filtered together. A tie goes to the smallest a, then the smallest b.
* The previous invested/cash state is read from ctx.holdings. When any sleeve
  switches, target weights are issued for all six ETFs, which also resets the
  unchanged sleeves to their target weights.
* Dates with a missing price in a sleeve are dropped before its returns are
  computed. A sleeve with fewer than 501 closes (or zero variance) stays in cash.
  lookback = 510 leaves a few spare rows above the 501 closes needed.
* Rule 8 describes the expected behaviour and imposes nothing on the code.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

SLEEVES = (
    ("EWJ",),
    ("ACWI",),
    ("AAXJ",),
    ("MCHI", "EWH", "EWT"),
)
SLEEVE_WEIGHT = 0.25
WINDOW = 500

# Grid in whole hundredths, so that a + b <= 0.995 is tested exactly (a + b <= 99).
GRID = [(a, b) for a in range(2, 21) for b in range(70, 99) if a + b <= 99]
ALPHAS = np.array([a for a, _ in GRID], dtype=float) / 100.0
BETAS = np.array([b for _, b in GRID], dtype=float) / 100.0


def calm_forecast(returns: np.ndarray) -> bool:
    """True if the next-session GARCH volatility is at most its window average."""
    e = returns - returns.mean()
    e2 = e ** 2
    target = float(e.var(ddof=1))
    if not target > 0.0:
        return False

    omega = (1.0 - ALPHAS - BETAS) * target
    h = np.empty((len(e2), len(ALPHAS)))
    h[0] = target
    for i in range(1, len(e2)):
        h[i] = omega + ALPHAS * e2[i - 1] + BETAS * h[i - 1]

    neg_likelihood = (np.log(h) + e2[:, None] / h).sum(axis=0)
    best = int(np.argmin(neg_likelihood))

    next_var = omega[best] + ALPHAS[best] * e2[-1] + BETAS[best] * h[-1, best]
    forecast = np.sqrt(next_var)
    mean_vol = np.sqrt(h[:, best]).mean()
    return bool(forecast <= mean_vol)


class Strategy(BaseStrategy):
    universe = ["EWJ", "ACWI", "AAXJ", "MCHI", "EWH", "EWT"]
    rebalance = "D"
    lookback = 510

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        target: dict[str, float] = {}
        for tickers in SLEEVES:
            closes = prices[list(tickers)].dropna().iloc[-(WINDOW + 1):]
            invested = False
            if len(closes) == WINDOW + 1:
                log_returns = np.log(closes).diff().iloc[1:]
                invested = calm_forecast(log_returns.mean(axis=1).to_numpy())
            weight = SLEEVE_WEIGHT / len(tickers) if invested else 0.0
            for ticker in tickers:
                target[ticker] = weight

        switched = any(
            (target[t] > 0.0) != (ctx.holdings.get(t, 0.0) > 0.0) for t in self.universe
        )
        return target if switched else None
