"""Bitcoin overreaction-frequency balance signal.

Paper: Caporale, G. M., Plastun, A. and Oliinyk, V. (2019), "Bitcoin
fluctuations and the frequency of price overreactions", Financial Markets and
Portfolio Management 33, 109-131. doi:10.1007/s11408-019-00332-5

Rules (meta.json "rules"):
1. Compute daily log returns of BTC-USD: ln(P_t) - ln(P_{t-1}).
2. A positive overreaction day is a day with log return >= +0.05; a negative
   overreaction day is a day with log return <= -0.04 (the paper's static
   thresholds).
3. On each daily decision date, count positive overreaction days (POS) and
   negative overreaction days (NEG) over the last 30 days, including the
   current day.
4. If POS > NEG, set the BTC-USD weight to +1.0. If NEG > POS, set it to -1.0.
   If they are equal (including 0 and 0), set it to 0 (cash).
5. Rebalance daily. Trades execute at the next session's close, as in the
   engine. No leverage beyond |weight| = 1.

Implementation notes
* Crypto runs on the 24/7 calendar, so "the last 30 days" are the last 30
  daily log returns (days t-29 .. t), which need 31 closes. With fewer than 31
  closes in the window the weight is 0.
* A NaN return (missing or non-positive price) counts as neither a positive nor
  a negative overreaction day.
* The target weight is sent every day ("rebalance daily"), so a short position
  is reset to exactly -1.0 each session.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

TICKER = "BTC-USD"
WINDOW = 30
POS_THRESHOLD = 0.05
NEG_THRESHOLD = -0.04


class Strategy(BaseStrategy):
    universe = [TICKER]
    rebalance = "D"
    lookback = 40

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        close = prices[TICKER].astype(float)
        if len(close) < WINDOW + 1:
            return {TICKER: 0.0}
        safe = close.where(close > 0.0)
        log_ret = np.log(safe).diff().iloc[-WINDOW:]
        pos = int((log_ret >= POS_THRESHOLD).sum())
        neg = int((log_ret <= NEG_THRESHOLD).sum())
        if pos > neg:
            return {TICKER: 1.0}
        if neg > pos:
            return {TICKER: -1.0}
        return {TICKER: 0.0}
