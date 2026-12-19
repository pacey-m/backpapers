"""Value and Momentum as a System (Japan-inclusive country ETF proxy).

Paper: Asness, C. S. (2011), "Momentum in Japan: The Exception that Proves
the Rule", The Journal of Portfolio Management 37(4), 67-75.
doi:10.3905/jpm.2011.37.4.067

Rules (meta.json "rules"):
1. At each month-end, take the month-end closes of the 16 ETFs (approximately
   every 21 sessions).
2. Momentum signal: total return from 12 months ago to 1 month ago (skip the
   latest month), about sessions t-252 to t-21.
3. Value proxy signal: minus the total return from about 30 months ago to 12
   months ago (sessions t-630 to t-252), a long-term reversal measure standing
   in for book-to-market.
4. Cross-sectionally rank the ETFs on each signal, convert each rank to a
   z-score, and average the two z-scores with equal weight to get a combined
   score.
5. Go long the top 5 ETFs by combined score and short the bottom 5, each with
   weight 0.2 on the long side and -0.2 on the short side. Gross exposure is
   2.0 and net exposure is 0.
6. Hold until the next month-end, then recompute. Skip any ETF without enough
   history.

Implementation notes
* Months are positional offsets of 21 sessions: with the decision date's close
  at row -1, "t-21" is row -22, "t-252" is row -253 and "t-630" is row -631.
  Prices are adjusted closes, so price ratios are total returns. The engine's
  forced first decision (not a month-end) uses the same offsets.
* An ETF needs valid prices at t-21, t-252 and t-630 to get both signals; ETFs
  lacking either signal are left out of the ranking (weight 0).
* Rank -> z-score: average ranks (ties share a rank), then standardised across
  the ranked ETFs as (rank - mean) / std with the population std (ddof=0).
* Ties in the combined score are broken by ticker (alphabetical) so the output
  is deterministic.
* If fewer than 10 ETFs can be ranked, the long and short sides each take
  floor(n/2) ETFs at +/-0.2 (never needed with this universe's history);
  with fewer than 2 ETFs the portfolio is flat.
* lookback = 640 sessions (631 rows needed for the t-630 price).
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

SKIP = 21          # sessions in the skipped latest month
MOM_START = 252    # 12 months ago
VALUE_START = 630  # about 30 months ago
N_SIDE = 5
LEG_WEIGHT = 0.2


def _rank_z(signal: pd.Series) -> pd.Series:
    ranks = signal.rank(method="average")
    std = float(ranks.std(ddof=0))
    if std <= 0.0:
        return ranks * 0.0
    return (ranks - ranks.mean()) / std


class Strategy(BaseStrategy):
    universe = [
        "EWJ", "EWA", "EWC", "EWG", "EWU", "EWQ", "EWL", "EWS",
        "EWH", "EWP", "EWI", "EWD", "EWN", "EWK", "EWO", "SPY",
    ]
    rebalance = "M"
    lookback = 640

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        if len(prices) < VALUE_START + 1:
            return {}
        p_skip = prices.iloc[-1 - SKIP]
        p_mom = prices.iloc[-1 - MOM_START]
        p_val = prices.iloc[-1 - VALUE_START]

        momentum = p_skip / p_mom - 1.0
        value = -(p_mom / p_val - 1.0)
        signals = pd.DataFrame({"mom": momentum, "val": value})
        signals = signals[(p_val > 0) & (p_mom > 0)].dropna()
        if len(signals) < 2:
            return {}

        combined = (_rank_z(signals["mom"]) + _rank_z(signals["val"])) / 2.0
        ordered = sorted(combined.items(), key=lambda kv: (-float(kv[1]), str(kv[0])))
        n = min(N_SIDE, len(ordered) // 2)

        out = {t: 0.0 for t in self.universe}
        for t, _ in ordered[:n]:
            out[str(t)] = LEG_WEIGHT
        for t, _ in ordered[len(ordered) - n:]:
            out[str(t)] = -LEG_WEIGHT
        return out
