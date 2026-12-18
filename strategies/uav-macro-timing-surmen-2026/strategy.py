"""UAV defense basket timed by NASDAQ, dollar and oil momentum.

Paper: Sürmen, Y. E. and Çetin, H. (2026), "Innovation, Geopolitical Risk, and
Trade-Related Macro-Financial Conditions in Unmanned Aerial Vehicle Equity
Pricing: Panel Evidence from 2018-2025", Türkiye İnsansız Hava Araçları
Dergisi. doi:10.51534/tiha.1969859

Rules (meta.json "rules"):
1. Universe: ten stocks, NOC, LMT, GD, RTX, BA, LHX, AVAV, KTOS, TXT, ESLT,
   each with a 10% target weight when invested.
2. Signal instruments (never traded, weight 0): QQQ (NASDAQ proxy), UUP
   (US dollar proxy), USO (oil proxy).
3. At each month-end, compute the trailing 21-session return of QQQ, UUP and USO.
4. Score = sign(QQQ return) - sign(UUP return) + sign(USO return), with
   sign = +1 if positive, -1 if negative and 0 if exactly zero.
5. If score > 0, set each of the ten stocks to a 10% weight (fully long,
   total 100%). Otherwise set all weights to 0 (cash, no interest).
6. Expected to be out of the market roughly 40-50% of the time.
7. Skip any stock that has no price on the decision date and keep its 10%
   slice in cash. Do not renormalise.

Implementation notes
* The trailing 21-session return is close[t] / close[t-21] - 1, i.e. the last
  row of ``prices`` against the row 21 sessions earlier (22 rows needed).
* A missing or non-finite signal return (not expected: the engine supplies
  full price history) counts as sign 0 in the score.
* Rule 6 is a descriptive expectation, not an instruction; nothing implements it.
* The engine's forced first decision is not a month-end; the latest close is
  used there as the "month-end" close.
* lookback = 30 sessions comfortably holds the 22 rows needed.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

STOCKS = ["NOC", "LMT", "GD", "RTX", "BA", "LHX", "AVAV", "KTOS", "TXT", "ESLT"]
SIGNALS = ["QQQ", "UUP", "USO"]
WINDOW = 21
SLICE = 0.10


def _sign(x: float) -> int:
    if not math.isfinite(x) or x == 0.0:
        return 0
    return 1 if x > 0.0 else -1


class Strategy(BaseStrategy):
    universe = STOCKS + SIGNALS
    rebalance = "M"
    lookback = 30

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        out = {t: 0.0 for t in self.universe}
        if len(prices) < WINDOW + 1:
            return out
        last = prices.iloc[-1]
        past = prices.iloc[-(WINDOW + 1)]
        ret = {s: float(last[s] / past[s] - 1.0) for s in SIGNALS}
        score = _sign(ret["QQQ"]) - _sign(ret["UUP"]) + _sign(ret["USO"])
        if score > 0:
            for t in STOCKS:
                px = float(last[t])
                if math.isfinite(px) and px > 0.0:
                    out[t] = SLICE
        return out
