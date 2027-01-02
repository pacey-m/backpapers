"""One-day price reversal across cryptocurrencies.

Paper: ElBahrawy, A., Alessandretti, L. and Baronchelli, A. (2019), "Wikipedia
and Digital Currencies: Interplay Between Collective Attention and Market
Performance", Frontiers in Blockchain 2, 12. doi:10.3389/fbloc.2019.00012

Rules (meta.json "rules"):
1. Universe: the 17 cryptocurrencies against the US dollar that the paper marks
   as having a Wikipedia page and margin trading (BTC, BCH, BTG, ADA, DASH,
   DOGE, EOS, ETH, ETC, LTC, XMR, NEO, OMG, XRP, XLM, USDT, ZEC). Each UTC
   calendar day is one session.
2. A coin becomes tradable once its daily dollar trading volume has exceeded
   100,000 USD on any day up to and including the decision day t. It also needs
   a closing price on both t and t-1.
3. Volume outlier filter: on decision day t, leave a coin out if its volume that
   day is more than 2 standard deviations above or below the average of its
   daily volume. The average and standard deviation use all of the coin's volume
   history up to and including t (our choice).
4. Signal: for each remaining coin compare the close on day t with the close on
   day t-1. If the price rose, the position is short. If it fell or was
   unchanged, the position is long.
5. Weights: with N coins passing the filters on day t, each gets +1/N (long) or
   -1/N (short), so gross exposure is 100% of NAV (equal weighting is our
   choice). Coins that do not pass get zero weight.
6. Timing: decide every day at the close of day t. The trade executes at the
   close of t+1 and the position is held until the close of t+2, when the next
   day's decision replaces it.

Implementation notes
* A full set of target weights is returned every day, so positions are reset to
  equal weight daily. The engine's next-close execution gives the timing of
  rule 6; no extra lag is added.
* Volume is taken as Yahoo reports it for crypto pairs, which is already in US
  dollars, so it is not multiplied by the price.
* "All volume history" (rules 2 and 3) is all the history the engine provides:
  with expanding = True it starts on the first day on which every instrument is
  priced, so earlier volume of the older coins is not used.
* The standard deviation is the sample one (n - 1). The outlier filter is
  skipped for a coin with fewer than 2 volume observations or zero deviation.
* A coin with missing or zero volume on day t gets zero weight.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

MIN_DOLLAR_VOLUME = 100_000.0
VOLUME_SD = 2.0


class Strategy(BaseStrategy):
    universe = [
        "BTC-USD",
        "BCH-USD",
        "BTG-USD",
        "ADA-USD",
        "DASH-USD",
        "DOGE-USD",
        "EOS-USD",
        "ETH-USD",
        "ETC-USD",
        "LTC-USD",
        "XMR-USD",
        "NEO-USD",
        "OMG-USD",
        "XRP-USD",
        "XLM-USD",
        "USDT-USD",
        "ZEC-USD",
    ]
    rebalance = "D"
    lookback = 2
    expanding = True
    fields = ["volume"]

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        target = {t: 0.0 for t in self.universe}
        if len(prices) < 2:
            return target

        volume = ctx.bars["volume"][self.universe]
        close_t = prices[self.universe].iloc[-1]
        close_prev = prices[self.universe].iloc[-2]
        volume_t = volume.iloc[-1]

        tradable = (volume > MIN_DOLLAR_VOLUME).any()
        priced = close_t.notna() & close_prev.notna()
        std = volume.std()
        outlier = (
            (volume.count() >= 2)
            & (std > 0.0)
            & ((volume_t - volume.mean()).abs() > VOLUME_SD * std)
        )
        passing = tradable & priced & (volume_t > 0.0) & ~outlier

        names = [t for t in self.universe if passing[t]]
        if not names:
            return target

        size = 1.0 / len(names)
        for t in names:
            target[t] = -size if close_t[t] > close_prev[t] else size
        return target
