"""G10 safe-haven minus risk-sensitive currency spread.

Paper: Goldberg, L. S. and Krogstrup, S. (2023), "International capital flow
pressures and global factors", Journal of International Economics.
doi:10.1016/j.jinteco.2023.103749
(The paper proposes no trading rule; this spread is Backpapers' own derivation.)

Rules (meta.json "rules"):
1. Universe: the nine pairs against USD. For each currency c define its daily
   return against USD: r_c = pair return for X_USD pairs, and minus the pair
   return for USD_X pairs (JPY, CHF, CAD, NOK, SEK). The currencies are EUR,
   GBP, AUD, NZD, JPY, CHF, CAD, NOK and SEK.
2. Risk factor F(t) = r_AUD(t) - r_JPY(t), the daily return of AUD against
   JPY, used as a risk-appetite proxy.
3. On the last session of each month, regress each currency's daily r_c on F
   over the last 260 weekdays and take the slope beta_c. Rank the nine
   currencies by beta_c.
4. Go long the 3 currencies with the lowest beta (safe-haven-like) and short
   the 3 with the highest beta, each at weight 1/6 of NAV, so gross exposure
   is 1.
5. Implement a long position in currency c as weight +1/6 on X_USD or -1/6 on
   USD_X, and a short position as the opposite sign.
6. Hold until the next month-end rebalance. The middle three currencies get
   weight 0.

Implementation notes
* r_c uses simple daily returns of the pair (pct_change); for USD_X pairs r_c
  is minus the pair's simple return, as the rules state.
* beta_c = cov(r_c, F) / var(F) over the last 260 daily returns (rows where
  every return is defined); lookback = 261 rows gives 260 returns.
* If fewer than 200 observations are available (or var(F) is zero), the month
  is skipped: ``None`` is returned and existing positions are kept.
* Ties in beta are broken by the currency order listed in rule 1.
* AUD and JPY mechanically sit at the beta extremes because they make up F;
  this is accepted.
* The engine's forced first decision is not a month-end; the same rule is
  applied on it.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

WINDOW = 260
MIN_OBS = 200
N_LEG = 3
LEG_WEIGHT = 1.0 / 6.0

# currency -> (pair, sign of r_c relative to the pair return)
CURRENCIES: list[tuple[str, str, float]] = [
    ("EUR", "EUR_USD", 1.0),
    ("GBP", "GBP_USD", 1.0),
    ("AUD", "AUD_USD", 1.0),
    ("NZD", "NZD_USD", 1.0),
    ("JPY", "USD_JPY", -1.0),
    ("CHF", "USD_CHF", -1.0),
    ("CAD", "USD_CAD", -1.0),
    ("NOK", "USD_NOK", -1.0),
    ("SEK", "USD_SEK", -1.0),
]


class Strategy(BaseStrategy):
    universe = [pair for _, pair, _ in CURRENCIES]
    rebalance = "M"
    lookback = WINDOW + 1

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        pair_ret = prices.pct_change().iloc[1:]
        ccy_ret = pd.DataFrame(
            {c: sign * pair_ret[pair] for c, pair, sign in CURRENCIES}
        ).iloc[-WINDOW:].dropna()
        if len(ccy_ret) < MIN_OBS:
            return None

        factor = ccy_ret["AUD"] - ccy_ret["JPY"]
        var_f = float(factor.var())
        if not var_f > 0.0:
            return None
        betas = {c: float(ccy_ret[c].cov(factor)) / var_f for c, _, _ in CURRENCIES}

        order = {c: i for i, (c, _, _) in enumerate(CURRENCIES)}
        lowest = sorted(order, key=lambda c: (betas[c], order[c]))[:N_LEG]
        highest = sorted(order, key=lambda c: (-betas[c], order[c]))[:N_LEG]

        out: dict[str, float] = {}
        for c, pair, sign in CURRENCIES:
            if c in lowest:
                out[pair] = float(sign * LEG_WEIGHT)
            elif c in highest:
                out[pair] = float(-sign * LEG_WEIGHT)
            else:
                out[pair] = 0.0
        return out
