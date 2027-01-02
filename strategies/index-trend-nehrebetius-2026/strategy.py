"""Nova Arc: weekly trend following on US equity index futures.

Paper: Dom Inwestycyjny Nehrebetius S.A. (2026), "RiskAnalysisVector: a
trade-filtering layer for rule-based crypto and FX strategies - a 12-month
own-account study", Zenodo. doi:10.5281/zenodo.24573856

Rules (meta.json "rules"):
1. Trade four futures: ES=F, NQ=F, RTY=F and YM=F. Decide once a week at the
   close of the week's last session; new weights are traded at the next
   session's close. Between weekly decisions nothing changes.
2. Momentum score of each index: count how many of its returns over the last 21,
   63 and 252 sessions (1, 3 and 12 months) are above zero, giving 0 to 3 (the
   counting rule is our choice).
3. Trend filter and exposure: an index may be held long only if its latest close
   is above the simple average of its last 200 daily closes and its score is at
   least 1. Its long weight is its base slice times score divided by 3 (scaling
   exposure this way is our choice). Otherwise its long weight is zero.
4. Growth/value tilt by relative strength: compare the average of the 21-, 63-
   and 252-session returns of NQ=F (growth) and YM=F (value). The stronger of
   the two gets a base slice of 37.5% and the weaker 12.5%; if they are equal,
   each gets 25%. ES=F and RTY=F always have a base slice of 25% (proxies,
   measure and slice sizes are our choice).
5. No leverage: the base slices add to 100%, so total long exposure never
   exceeds 100% of NAV, and whatever is not held stays in cash.
6. Stop per index: build weekly bars from daily data and compute the weekly ATR
   as the 14-week simple average of true range divided by the previous week's
   close (period and averaging are our choice). When a long leg is opened,
   record that week's close and ATR fraction. At a later weekly decision, if the
   close is at or below entry close times (1 minus 3 times the recorded ATR
   fraction), close the leg for that week. It may reopen from the next weekly
   decision if the conditions of rule 3 hold (fixed stop from entry, weekly
   checking and re-entry are our choice).
7. Partial hedge: if at least two of the four indices close below their 200-day
   average at the weekly decision, sell short ES=F with notional equal to half
   of the total long weight held that week, netted against any long ES=F weight.
   Otherwise there is no hedge (the count of two, the half size and the use of
   ES=F are our choice). The strategy is expected to be long most weeks and to
   be reduced or in cash mainly during broad market declines.

Implementation notes
* The state of each long leg (on/off, entry close, entry ATR fraction) is rebuilt
  on every call by replaying all weekly decisions from the first price. The
  engine's entry price is not used, because ES=F nets the long leg against the
  hedge.
* A weekly decision is the last session of each ISO week in the data, the
  decision date included. (On the engine's forced first decision, which may fall
  mid-week, the partial week counts as a week.)
* The replay starts, with all legs flat, at the first week that has at least 253
  daily closes and 15 weekly bars.
* The stop is a close-based stop, checked on weekly closes only. A stopped leg is
  not reopened in the same week.
* A leg that stays on keeps its original entry close and ATR fraction; its weight
  is recomputed each week from the current score and base slice.
* A week's true range is max(H-L, |H-prevC|, |L-prevC|). Holiday-shortened weeks
  count as normal weeks. A leg is not opened while its ATR is unknown.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

MARKETS = ["ES=F", "NQ=F", "RTY=F", "YM=F"]
MOMENTUM_SESSIONS = (21, 63, 252)
SMA_SESSIONS = 200
ATR_WEEKS = 14
STOP_ATR_MULTIPLE = 3.0
MIN_CLOSES = 253
MIN_WEEKS = ATR_WEEKS + 1
BASE_SLICE = 0.25
STRONG_SLICE = 0.375
WEAK_SLICE = 0.125
HEDGE_MIN_BELOW = 2
HEDGE_RATIO = 0.5
HEDGE_MARKET = "ES=F"


class Strategy(BaseStrategy):
    universe = ["ES=F", "NQ=F", "RTY=F", "YM=F"]
    rebalance = "W"
    lookback = MIN_CLOSES
    expanding = True
    fields = ["high", "low"]

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        close = prices[MARKETS]
        weeks = close.index.to_period("W")
        # Row of the last session of each week; the decision date is always one.
        ends = np.flatnonzero(np.append(np.asarray(weeks[1:] != weeks[:-1]), True))

        week_close = close.to_numpy()[ends]
        week_high = ctx.bars["high"][MARKETS].groupby(weeks).max().to_numpy()
        week_low = ctx.bars["low"][MARKETS].groupby(weeks).min().to_numpy()
        atr = self._atr_fraction(week_high, week_low, week_close)

        sma = close.rolling(SMA_SESSIONS).mean().to_numpy()[ends]
        returns = np.stack([(close / close.shift(n) - 1.0).to_numpy()[ends] for n in MOMENTUM_SESSIONS])
        score = (returns > 0.0).sum(axis=0)
        eligible = (week_close > sma) & (score >= 1)

        # Replay every weekly decision to find which long legs are on.
        is_on = np.zeros(len(MARKETS), dtype=bool)
        entry_close = np.zeros(len(MARKETS))
        entry_atr = np.zeros(len(MARKETS))
        ready = (ends >= MIN_CLOSES - 1) & (np.arange(len(ends)) >= MIN_WEEKS - 1)
        for k in np.flatnonzero(ready):
            stopped = is_on & (week_close[k] <= entry_close * (1.0 - STOP_ATR_MULTIPLE * entry_atr))
            opened = ~is_on & eligible[k] & np.isfinite(atr[k])
            is_on = (is_on & ~stopped & eligible[k]) | opened
            entry_close = np.where(opened, week_close[k], entry_close)
            entry_atr = np.where(opened, atr[k], entry_atr)

        # Growth/value tilt on the decision date.
        strength = returns[:, -1, :].mean(axis=0)
        growth, value = MARKETS.index("NQ=F"), MARKETS.index("YM=F")
        base = np.full(len(MARKETS), BASE_SLICE)
        if strength[growth] > strength[value]:
            base[growth], base[value] = STRONG_SLICE, WEAK_SLICE
        elif strength[value] > strength[growth]:
            base[value], base[growth] = STRONG_SLICE, WEAK_SLICE

        long_weight = np.where(is_on, base * score[-1] / len(MOMENTUM_SESSIONS), 0.0)
        target = {ticker: float(w) for ticker, w in zip(MARKETS, long_weight)}

        if int((week_close[-1] < sma[-1]).sum()) >= HEDGE_MIN_BELOW:
            target[HEDGE_MARKET] -= HEDGE_RATIO * float(long_weight.sum())
        return target

    def _atr_fraction(self, high: np.ndarray, low: np.ndarray, close: np.ndarray) -> np.ndarray:
        """14-week mean of true range / previous weekly close (weeks x markets)."""
        true_range = np.full(close.shape, np.nan)
        previous = close[:-1]
        true_range[1:] = np.maximum.reduce([
            high[1:] - low[1:],
            np.abs(high[1:] - previous),
            np.abs(low[1:] - previous),
        ]) / previous
        return pd.DataFrame(true_range).rolling(ATR_WEEKS).mean().to_numpy()
