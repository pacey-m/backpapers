"""Kernel-regression tactical allocation across hedge fund styles.

Paper: Anand, G., Kutsarov, I., Maier, T. and Storr, M. (2013), "The Influence
of Macroeconomic and Behavioral Factors on Tactical Strategy Allocation (TSA)
for Funds of Hedge Funds", The Journal of Wealth Management 16(2), 63.
doi:10.3905/jwm.2013.16.2.063

Rules (meta.json "rules"):
1. Five sleeves are each defined by a daily return made from simple daily ETF
   returns r: (1) long/short equity = r(FTLS); (2) merger arbitrage = r(MNA);
   (3) managed futures = r(WTMF); (4) high-yield credit = r(HYG) - 0.5*r(IEF);
   (5) convertible arbitrage = r(CWB) - 0.6*r(SPY).
2. Four factors are computed at any session s. Leading-indicator proxy: the
   126-session change in ln(XLY/XLP). Volatility: the mean of the ^VIX close
   over the last 21 sessions. Risk aversion: the 63-session total return of IEF
   minus the 63-session total return of HYG. Crowdedness: the average of the 10
   pairwise correlations of the five sleeves' daily returns over the last 63
   sessions.
3. Decide on the last session t of each month. Build training samples at
   sessions s = t-21, t-26, t-31, ... (every 5 sessions backwards), as far as
   the available history allows all four factors to be computed at s.
4. For each sample, the target of each sleeve is its compounded daily return
   over sessions s+1 to s+21, so no data after t is used.
5. Standardise each factor with the mean and standard deviation of the training
   samples, and standardise the factor values at t with the same figures.
6. For each sleeve, forecast the next 21-session return by Nadaraya-Watson
   kernel regression: a weighted average of the sample targets, with weight
   exp(-0.5 * squared Euclidean distance between the standardised factors of
   the sample and of t, divided by h^2), where h = n^(-1/8) and n is the number
   of samples.
7. Keep the sleeves with a forecast above zero, rank them by forecast divided
   by the standard deviation of the sleeve's daily returns over the last 63
   sessions, and select at most the top three.
8. Give each selected sleeve a size of one third of NAV. The ETF weights are
   one third times the sleeve's leg coefficients (for example, high-yield credit
   is +0.333 HYG and -0.167 IEF), with weights in the same ETF added together.
   Unfilled thirds stay in cash.
9. If fewer than 60 training samples are available, hold only cash. XLY, XLP
   and ^VIX always have zero weight. Weights are held until the next month-end.

Implementation notes
* Missing closes are forward-filled. A sample needs 126 prior sessions in the
  window (the longest factor) and finite factors and targets.
* lookback = 700 sessions, which gives about 110 training samples.
* Standard deviations are sample standard deviations (ddof=1). A factor with
  zero standard deviation gets a standardised value of 0.
* The minimum squared distance is subtracted before exponentiating, which leaves
  the weighted average unchanged and avoids all-zero underflow.
* If a factor cannot be computed at t, the portfolio holds cash.
* Ties in the ranking keep the sleeve order of rule 1.
* The engine's forced initial decision is not a month-end; the latest session is
  then used as t.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

SLEEVES = {
    "long_short_equity": {"FTLS": 1.0},
    "merger_arbitrage": {"MNA": 1.0},
    "managed_futures": {"WTMF": 1.0},
    "high_yield_credit": {"HYG": 1.0, "IEF": -0.5},
    "convertible_arbitrage": {"CWB": 1.0, "SPY": -0.6},
}
LEI_WINDOW = 126
VIX_WINDOW = 21
RISK_WINDOW = 63
CORR_WINDOW = 63
RANK_VOL_WINDOW = 63
HORIZON = 21
SPACING = 5
MIN_SAMPLES = 60
MAX_SLEEVES = 3
SLEEVE_SIZE = 1.0 / 3.0


def _crowding(window: np.ndarray) -> float:
    """Average pairwise correlation of the sleeve returns in ``window``."""
    if not np.isfinite(window).all():
        return float("nan")
    corr = pd.DataFrame(window).corr().to_numpy()
    return float(corr[np.triu_indices(corr.shape[0], k=1)].mean())


class Strategy(BaseStrategy):
    universe = ["FTLS", "MNA", "WTMF", "HYG", "IEF", "CWB", "SPY", "XLY", "XLP", "^VIX"]
    rebalance = "M"
    lookback = 700

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        target = {ticker: 0.0 for ticker in self.universe}
        px = prices.ffill()
        last = len(px) - 1
        if last < LEI_WINDOW:
            return target

        rets = px / px.shift(1) - 1.0
        sleeves = pd.DataFrame(
            {
                name: sum(coef * rets[ticker] for ticker, coef in legs.items())
                for name, legs in SLEEVES.items()
            }
        )
        daily = sleeves.to_numpy(dtype=float)

        log_ratio = np.log(px["XLY"] / px["XLP"])
        lei = (log_ratio - log_ratio.shift(LEI_WINDOW)).to_numpy(dtype=float)
        vol = px["^VIX"].rolling(VIX_WINDOW).mean().to_numpy(dtype=float)
        ief_return = px["IEF"] / px["IEF"].shift(RISK_WINDOW) - 1.0
        hyg_return = px["HYG"] / px["HYG"].shift(RISK_WINDOW) - 1.0
        aversion = (ief_return - hyg_return).to_numpy(dtype=float)

        def factors_at(s: int) -> np.ndarray:
            crowd = _crowding(daily[s - CORR_WINDOW + 1 : s + 1])
            return np.array([lei[s], vol[s], aversion[s], crowd], dtype=float)

        now = factors_at(last)
        if not np.isfinite(now).all():
            return target

        features = []
        outcomes = []
        for s in range(last - HORIZON, LEI_WINDOW - 1, -SPACING):
            x = factors_at(s)
            y = np.prod(1.0 + daily[s + 1 : s + HORIZON + 1], axis=0) - 1.0
            if np.isfinite(x).all() and np.isfinite(y).all():
                features.append(x)
                outcomes.append(y)

        n = len(features)
        if n < MIN_SAMPLES:
            return target

        sample_x = np.array(features)
        sample_y = np.array(outcomes)
        mean = sample_x.mean(axis=0)
        std = sample_x.std(axis=0, ddof=1)
        scale = np.where(std > 0.0, std, 1.0)
        z_samples = np.where(std > 0.0, (sample_x - mean) / scale, 0.0)
        z_now = np.where(std > 0.0, (now - mean) / scale, 0.0)

        bandwidth = n ** (-1.0 / 8.0)
        distance = ((z_samples - z_now) ** 2).sum(axis=1)
        kernel = np.exp(-0.5 * (distance - distance.min()) / bandwidth ** 2)
        forecast = kernel @ sample_y / kernel.sum()

        recent_std = daily[-RANK_VOL_WINDOW:].std(axis=0, ddof=1)
        scores = {
            name: float(forecast[i] / recent_std[i])
            for i, name in enumerate(SLEEVES)
            if forecast[i] > 0.0 and recent_std[i] > 0.0
        }
        selected = sorted(scores, key=lambda name: scores[name], reverse=True)[:MAX_SLEEVES]

        for name in selected:
            for ticker, coef in SLEEVES[name].items():
                target[ticker] += SLEEVE_SIZE * coef
        return target
