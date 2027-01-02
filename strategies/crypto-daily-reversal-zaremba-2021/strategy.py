"""One-day reversal in the cross-section of cryptocurrencies.

Paper: Zaremba, A., Bilgin, M. H., Long, H., Mercik, A. R. and Szczygielski, J. J. (2021),
"Up or down? Short-term reversal, momentum, and liquidity effects in cryptocurrency
markets", International Review of Financial Analysis 78, 101908.
doi:10.1016/j.irfa.2021.101908

Rules (meta.json "rules"):
1. Every calendar day d (UTC, weekends included), a coin from the list of 30 is
   eligible if it has a positive close on both d and d-1 and a positive reported
   volume on d.
2. For each eligible coin, the signal is its last one-day log return,
   ln(close on d) minus ln(close on d-1). Values beyond +2.0 or -2.0 are capped at
   those limits.
3. Each day, rank the eligible coins on this signal and form quintiles. Each extreme
   quintile holds k = floor(n/5) of the n eligible coins; ties are broken
   alphabetically by ticker (our choice). If fewer than 10 coins are eligible, hold
   only cash (our choice).
4. Go long the k coins with the lowest signal, equally weighted at +1/k each (+100%
   of NAV in total). Go short the k coins with the highest signal, equally weighted
   at -1/k each (-100% in total). All other coins have zero weight.
5. Rebuild the portfolio every day and hold it for one day. The weights decided with
   day d's close are traded at the close of day d+1.

Implementation notes
* Coins are sorted ascending by (signal, ticker): the first k are the longs and the
  last k the shorts.
* Closes are not forward-filled: a missing value on d or d-1, or missing volume on d,
  makes the coin ineligible.
* Every decision returns a weight for all 30 coins (zero if not selected).
* 1/k is rounded down at the 12th decimal so that floating-point addition can never
  take gross exposure above 2.0.
* The one-day delay between signal and trade (rule 5) is the engine's execution lag.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

SIGNAL_CAP = 2.0
QUANTILES = 5
MIN_ELIGIBLE = 10
WEIGHT_SCALE = 1e12


class Strategy(BaseStrategy):
    universe = [
        "BTC-USD", "ETH-USD", "XRP-USD", "LTC-USD", "BCH-USD",
        "ADA-USD", "XLM-USD", "EOS-USD", "TRX-USD", "XMR-USD",
        "DASH-USD", "ETC-USD", "NEO-USD", "ZEC-USD", "DOGE-USD",
        "BNB-USD", "LINK-USD", "XEM-USD", "QTUM-USD", "WAVES-USD",
        "DCR-USD", "BAT-USD", "ZRX-USD", "LSK-USD", "DGB-USD",
        "SC-USD", "BTG-USD", "BTS-USD", "MANA-USD", "KNC-USD",
    ]
    rebalance = "D"
    lookback = 2
    fields = ["volume"]

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        target = {ticker: 0.0 for ticker in self.universe}
        if len(prices) < 2:
            return target

        closes = prices[self.universe].iloc[-2:].to_numpy(dtype=float)
        previous, latest = closes[0], closes[1]
        volume = ctx.bars["volume"][self.universe].iloc[-1].to_numpy(dtype=float)
        eligible = (previous > 0.0) & (latest > 0.0) & (volume > 0.0)

        count = int(eligible.sum())
        if count < MIN_ELIGIBLE:
            return target

        signal = np.clip(np.log(latest[eligible]) - np.log(previous[eligible]), -SIGNAL_CAP, SIGNAL_CAP)
        names = [ticker for ticker, ok in zip(self.universe, eligible) if ok]
        ranked = [ticker for _, ticker in sorted(zip(signal.tolist(), names))]

        k = count // QUANTILES
        size = math.floor(WEIGHT_SCALE / k) / WEIGHT_SCALE
        for ticker in ranked[:k]:
            target[ticker] = size
        for ticker in ranked[-k:]:
            target[ticker] = -size
        return target
