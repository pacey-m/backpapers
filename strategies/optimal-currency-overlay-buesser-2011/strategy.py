"""Mean-variance optimal currency overlay for a Swiss franc investor.

Paper: Buesser, R. (2011), "What Currency Hedge Ratio Is Optimal".
http://www.schweizerpersonalvorsorge.ch/fileadmin/user_uploads/Dateien/Downloads/studie_algofin.pdf

Rules (meta.json "rules"):
1. Decide on the last session of each month, using adjusted daily closes up to
   and including that day.
2. Build weekly returns by sampling closes every 5th session counting backwards
   from the decision date, using the 105 most recent sampled closes (104 weekly
   returns). If any of the eleven ETFs lacks a price for any sampled date, hold
   no positions.
3. The Swiss franc leg is FXF. The excess return of each foreign currency over
   the franc is z = (1 + r_c) / (1 + r_FXF) - 1, where r_c is the weekly return
   of BIL (US dollar), FXE (euro), FXB (sterling) or FXY (yen).
4. Compute each asset's currency-hedged excess return as its return over the
   cash of its own currency: SPY and IEF: (1 + r_asset) / (1 + r_BIL) - 1;
   EZU: (1 + r_EZU) / (1 + r_FXE) - 1; EWU: (1 + r_EWU) / (1 + r_FXB) - 1;
   EWJ: (1 + r_EWJ) / (1 + r_FXY) - 1; EWL: (1 + r_EWL) / (1 + r_FXF) - 1.
5. The hedged asset portfolio return y has fixed weights: EWL 20%, SPY 20%,
   EZU 10%, EWU 5%, EWJ 5%, IEF 40%. These assets are never traded.
6. Over the 104 weeks, estimate the mean vector m and sample covariance matrix S
   of the four currency excess returns z, and the vector c of covariances
   between each z and y.
7. Compute the optimal currency exposures h = S^-1 (m / 5 - c), where 5 is the
   risk aversion coefficient.
8. Cap each of the four exposures to the range -0.4 to +0.4.
9. Set the target weights to BIL = h_USD, FXE = h_EUR, FXB = h_GBP,
   FXY = h_JPY and FXF = -(h_USD + h_EUR + h_GBP + h_JPY). All other ETFs have
   weight 0.
10. If the sum of absolute target weights exceeds 2, scale all five traded
    weights down proportionally so that the sum equals 2. The rest of the
    capital stays uninvested.

Implementation notes
* Sampled rows are positions -1, -6, -11, ... of the price history; the latest
  105 are kept (521 sessions). Weekly returns are simple returns between
  consecutive sampled closes.
* A history too short to give 105 sampled closes counts as missing prices, so
  no positions are held.
* S and c both use ddof=1.
* h is found with np.linalg.solve, falling back to np.linalg.lstsq if S is
  singular.
* The engine's forced initial decision is not a month-end; the same calculation
  is applied to the history ending on that date.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

STEP = 5
SAMPLES = 105
RISK_AVERSION = 5.0
CAP = 0.4
MAX_GROSS = 2.0

FRANC = "FXF"
CURRENCIES = ["BIL", "FXE", "FXB", "FXY"]  # USD, EUR, GBP, JPY
# Each asset and the cash ETF of its own currency.
ASSET_CASH = {
    "EWL": "FXF",
    "SPY": "BIL",
    "EZU": "FXE",
    "EWU": "FXB",
    "EWJ": "FXY",
    "IEF": "BIL",
}
ASSET_WEIGHTS = {
    "EWL": 0.20,
    "SPY": 0.20,
    "EZU": 0.10,
    "EWU": 0.05,
    "EWJ": 0.05,
    "IEF": 0.40,
}


class Strategy(BaseStrategy):
    universe = ["BIL", "FXE", "FXB", "FXY", "FXF", "SPY", "EWL", "EZU", "EWU", "EWJ", "IEF"]
    rebalance = "M"
    lookback = (SAMPLES - 1) * STEP + 1

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        # Every 5th row counting back from the decision date, in time order.
        sampled = prices[self.universe].iloc[::-1].iloc[::STEP].iloc[:SAMPLES].iloc[::-1]
        if len(sampled) < SAMPLES or sampled.isna().to_numpy().any():
            return {}

        gross_returns = (sampled / sampled.shift(1)).iloc[1:]  # 1 + r
        z = pd.DataFrame({c: gross_returns[c] / gross_returns[FRANC] - 1.0 for c in CURRENCIES})
        y = sum(
            weight * (gross_returns[asset] / gross_returns[ASSET_CASH[asset]] - 1.0)
            for asset, weight in ASSET_WEIGHTS.items()
        )

        z_values = z.to_numpy()
        y_values = y.to_numpy()
        mean = z_values.mean(axis=0)
        joint_cov = np.cov(np.column_stack([z_values, y_values]), rowvar=False, ddof=1)
        n = len(CURRENCIES)
        cov = joint_cov[:n, :n]
        cov_with_assets = joint_cov[:n, n]

        target = mean / RISK_AVERSION - cov_with_assets
        try:
            exposure = np.linalg.solve(cov, target)
        except np.linalg.LinAlgError:
            exposure = np.linalg.lstsq(cov, target, rcond=None)[0]
        if not np.isfinite(exposure).all():
            return {}
        exposure = np.clip(exposure, -CAP, CAP)

        weights = {c: float(h) for c, h in zip(CURRENCIES, exposure)}
        weights[FRANC] = -float(exposure.sum())

        gross = sum(abs(w) for w in weights.values())
        if gross > MAX_GROSS:
            scale = MAX_GROSS / gross
            weights = {t: w * scale for t, w in weights.items()}
        return weights
