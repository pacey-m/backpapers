"""Delta-neutral pair: long ETF, short 2x leveraged ETF, rebalanced weekly.

Paper: Avellaneda, M. and Zhang, S. (2010), "Path-Dependence of Leveraged ETF
Returns", SIAM Journal on Financial Mathematics 1, 586-603.
doi:10.1137/090760805

Rules (meta.json "rules"):
1. Trade 16 pairs (underlying ETF / 2x long fund): QQQ/QLD, DIA/DDM, SPY/SSO,
   IJH/MVV, IJR/SAA, IWM/UWM, IYM/UYM, IYK/UGE, IYC/UCC, IYF/UYG, IYH/RXL,
   IYJ/UXI, IYE/DIG, IYR/URE, IYW/ROM, IDU/UPW.
2. In every pair, be long the underlying ETF and short the 2x fund, with the
   dollar value of the short equal to the dollar value of the long divided by
   the leverage ratio of 2. This makes the pair neutral to the underlying when
   it is set.
3. Reset all positions to these targets on the last session of each week (fixed
   weekly rebalancing, the paper's headline frequency of about one week).
   Between rebalancings the positions drift; there is no band trigger.
4. Give each pair an equal share (our choice): with N pairs that have a price on
   the decision date (normally 16), the weight of each underlying ETF is +1/N
   and of each 2x fund is -1/(2N). Total long is 100% of NAV, total short 50%.
   The position is always on, with no entry signal, filter or stop (our choice
   of sizing).

Implementation notes
* A pair counts towards N only if both of its tickers have a price on the
  decision date (the last row of ``prices``). Otherwise both get weight 0.
* The full target weights are returned on every call, so positions are reset
  each week. The engine's forced initial decision is treated the same way.
* Only the latest close is needed, so lookback = 1.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

# (underlying ETF, 2x long fund)
PAIRS = [
    ("QQQ", "QLD"),
    ("DIA", "DDM"),
    ("SPY", "SSO"),
    ("IJH", "MVV"),
    ("IJR", "SAA"),
    ("IWM", "UWM"),
    ("IYM", "UYM"),
    ("IYK", "UGE"),
    ("IYC", "UCC"),
    ("IYF", "UYG"),
    ("IYH", "RXL"),
    ("IYJ", "UXI"),
    ("IYE", "DIG"),
    ("IYR", "URE"),
    ("IYW", "ROM"),
    ("IDU", "UPW"),
]
LEVERAGE_RATIO = 2.0


class Strategy(BaseStrategy):
    universe = [ticker for pair in PAIRS for ticker in pair]
    rebalance = "W"
    lookback = 1

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        close = prices.iloc[-1]
        live = [
            (underlying, fund)
            for underlying, fund in PAIRS
            if pd.notna(close[underlying]) and pd.notna(close[fund])
        ]
        target = {ticker: 0.0 for ticker in self.universe}
        if not live:
            return target
        long_weight = 1.0 / len(live)
        for underlying, fund in live:
            target[underlying] = long_weight
            target[fund] = -long_weight / LEVERAGE_RATIO
        return target
