"""Long-short asset classes on variance risk premium and risk-regime forecasts.

Paper: Luo, Y., Wang, S. and Jussa, J. (report dated September 2013, posted on
arXiv in 2025), "Dynamic allocation: extremes, tail dependence, and regime
Shifts", Deutsche Bank Quantitative Strategy. arXiv:2506.12587.
doi:10.48550/arxiv.2506.12587

Rules (meta.json "rules"):
1. Traded assets (11): IWB, IWM, EFA, EEM, RWO, GOVT, HYG, IEF, EMB, GSG, GLD.
   ^VIX, ^GSPC, URTH and AGG are signals only and always have weight 0 (GSG is
   both traded and part of the risk signal).
2. Decide on the last session of each month. A month-end is the last session of a
   calendar month in the available history, including the decision date.
3. Variance risk premium at month-end m: VRP_m = (VIX close at m)^2 - (252/21) *
   sum over the last 21 sessions ending at m of (100 * ln(GSPC_d / GSPC_d-1))^2.
4. Global risk series: the daily return of a proxy portfolio is 0.5 * URTH return
   + 0.4 * AGG return + 0.1 * GSG return (simple returns). Its exponentially
   weighted daily variance is v_d = 0.94 * v_d-1 + 0.06 * r_d^2, started at the
   mean of the squared first 60 returns in the history (v is defined from the
   60th return on). Risk at month-end m is sqrt(v_m).
5. Usable month-ends are those where both VRP and risk are defined. Take the most
   recent usable month-ends up to the decision date, at most 31 (giving at most
   30 regression observations).
6. High-risk dummy: compute the median of the risk values over that set of
   month-ends (including the current one). H_m = 1 if risk at m is strictly above
   this median, otherwise 0. The median and all dummies are recomputed at every
   decision.
7. For each of the 11 assets, run an ordinary least squares regression over
   consecutive month-end pairs in the set: the asset's simple return from
   month-end m-1 to m on a constant, VRP_m-1 and H_m-1.
8. Require at least 24 regression observations for an asset (all with prices
   available); if H does not vary across the observations, drop it from the
   regression. Assets with fewer observations are not ranked.
9. Forecast each asset's next-month return as intercept + b1 * VRP_t + b2 * H_t,
   using the values at the decision date t.
10. Rank the assets by forecast. Give +1/3 to each of the 3 highest and -1/3 to
    each of the 3 lowest (100% long, 100% short); all others get 0. If fewer than
    6 assets can be ranked, hold nothing.

Implementation notes
* Signal inputs: ^VIX and ^GSPC are forward-filled at most 3 sessions, then
  sessions with any signal input still missing are dropped before returns are
  computed. If VRP or risk cannot be computed at the decision date, all weights
  are zero.
* "The history" is the price window passed in (lookback = 720 sessions), so the
  variance seed uses the first 60 returns of that window. 720 rows are enough for
  31 month-ends after the 60-return seed.
* The engine's forced initial decision is not necessarily a month-end; there the
  decision date stands in as the current month-end.
* Regression pairs must be adjacent calendar months. Forecast ties are broken by
  the order of the traded list.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

ASSETS = ["IWB", "IWM", "EFA", "EEM", "RWO", "GOVT", "HYG", "IEF", "EMB", "GSG", "GLD"]
VIX = "^VIX"
SPX = "^GSPC"
PROXY_WEIGHTS = {"URTH": 0.5, "AGG": 0.4, "GSG": 0.1}
FFILL_LIMIT = 3
RV_WINDOW = 21
EWMA_DECAY = 0.94
SEED_RETURNS = 60
MAX_MONTH_ENDS = 31
MIN_OBS = 24
N_SIDE = 3
SIDE_WEIGHT = 1.0 / 3.0


class Strategy(BaseStrategy):
    universe = ASSETS + [VIX, SPX, "URTH", "AGG"]
    rebalance = "M"
    lookback = 720

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        flat = {t: 0.0 for t in self.universe}

        inputs = pd.concat(
            [prices[[VIX, SPX]].ffill(limit=FFILL_LIMIT), prices[list(PROXY_WEIGHTS)]],
            axis=1,
        ).dropna()
        today = prices.index[-1]
        # The first return is undefined, so the seed needs SEED_RETURNS + 1 rows.
        if len(inputs) <= SEED_RETURNS or inputs.index[-1] != today:
            return flat

        # Variance risk premium.
        log_ret = 100.0 * np.log(inputs[SPX] / inputs[SPX].shift(1))
        realised = (log_ret ** 2).rolling(RV_WINDOW).sum() * 252.0 / RV_WINDOW
        vrp = inputs[VIX] ** 2 - realised

        # EWMA risk of the proxy portfolio, seeded at the 60th return.
        proxy = sum(
            w * (inputs[t] / inputs[t].shift(1) - 1.0) for t, w in PROXY_WEIGHTS.items()
        )
        squared = proxy.iloc[1:] ** 2
        seeded = squared.iloc[SEED_RETURNS - 1:].copy()
        seeded.iloc[0] = squared.iloc[:SEED_RETURNS].mean()
        risk = np.sqrt(seeded.ewm(alpha=1.0 - EWMA_DECAY, adjust=False).mean())

        # Month-end table, indexed by calendar month.
        month_ends = prices.index[~prices.index.to_period("M").duplicated(keep="last")]
        months = month_ends.to_period("M")
        signals = pd.DataFrame(
            {
                "vrp": vrp.reindex(month_ends).to_numpy(),
                "risk": risk.reindex(month_ends).to_numpy(),
            },
            index=months,
        )
        closes = prices.loc[month_ends, ASSETS].set_axis(months, axis=0)
        returns = closes / closes.shift(1) - 1.0

        sample = signals.dropna().iloc[-MAX_MONTH_ENDS:]
        if len(sample) <= MIN_OBS or sample.index[-1] != months[-1]:
            return flat
        high = (sample["risk"] > sample["risk"].median()).astype(float)

        # Pairs (m-1, m) of adjacent calendar months, both in the sample.
        adjacent = (sample.index[1:] - 1) == sample.index[:-1]
        current = sample.index[1:][adjacent]
        previous = current - 1
        x_vrp = sample.loc[previous, "vrp"].to_numpy()
        x_high = high.loc[previous].to_numpy()
        vrp_now = float(sample["vrp"].iloc[-1])
        high_now = float(high.iloc[-1])

        forecasts: dict[str, float] = {}
        for ticker in ASSETS:
            y = returns.loc[current, ticker].to_numpy()
            valid = np.isfinite(y)
            n_obs = int(valid.sum())
            if n_obs < MIN_OBS:
                continue
            columns = [np.ones(n_obs), x_vrp[valid]]
            point = [1.0, vrp_now]
            if np.unique(x_high[valid]).size > 1:
                columns.append(x_high[valid])
                point.append(high_now)
            coef = np.linalg.lstsq(np.column_stack(columns), y[valid], rcond=None)[0]
            forecast = float(np.dot(coef, point))
            if np.isfinite(forecast):
                forecasts[ticker] = forecast

        if len(forecasts) < 2 * N_SIDE:
            return flat

        # Stable sort: ties keep the order of the traded list.
        ranked = sorted(forecasts, key=lambda t: -forecasts[t])
        weights = dict(flat)
        for ticker in ranked[:N_SIDE]:
            weights[ticker] = SIDE_WEIGHT
        for ticker in ranked[-N_SIDE:]:
            weights[ticker] = -SIDE_WEIGHT
        return weights
