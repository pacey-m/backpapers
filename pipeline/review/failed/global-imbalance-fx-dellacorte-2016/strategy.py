"""Global imbalance currency strategy (debtor minus creditor G10 currencies).

Paper: Della Corte, P., Riddiough, S. and Sarno, L. (2016), "Currency Premia
and Global Imbalances", Review of Financial Studies 29(8), 2161-2193.
doi:10.1093/rfs/hhw038

Rules (meta.json "rules"):
1. Fixed groups (an approximation of the paper's annual nfa/ldc sort): debtor
   leg = AUD, NZD, GBP; creditor leg = CHF, JPY, EUR. USD is the numeraire and
   carries no position.
2. At each month-end (last session of the month), set the target weights below.
   They are the same every month, so the monthly rebalance only restores the
   equal weights.
3. Long AUD_USD, NZD_USD and GBP_USD at +1/6 NAV each.
4. Short the creditor currencies: long USD_CHF and USD_JPY at +1/6 NAV each,
   and short EUR_USD at -1/6 NAV.
5. Gross exposure is 1.0 and the net currency exposure against USD is zero. The
   rollover (interest differential) is earned by the engine on each position.
6. No stops and no other filters. The strategy is always invested.

Implementation notes
* The weights are constant and returned on every decision date, including the
  engine's forced first decision (which is not a month-end), so the portfolio
  is invested from the start.
* Weights are notional exposure; carry is credited by the engine, so prices
  are not read at all. ``weights`` does constant work (it only copies a
  six-entry dict), so it returns immediately whatever the input.
* lookback is minimal because no signal is computed.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

SLOT = 1.0 / 6.0
TARGET: dict[str, float] = {
    "AUD_USD": SLOT,   # long AUD vs USD
    "NZD_USD": SLOT,   # long NZD vs USD
    "GBP_USD": SLOT,   # long GBP vs USD
    "USD_CHF": SLOT,   # short CHF vs USD
    "USD_JPY": SLOT,   # short JPY vs USD
    "EUR_USD": -SLOT,  # short EUR vs USD
}


class Strategy(BaseStrategy):
    universe = ["AUD_USD", "NZD_USD", "GBP_USD", "USD_CHF", "USD_JPY", "EUR_USD"]
    rebalance = "M"
    lookback = 5

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        return dict(TARGET)
