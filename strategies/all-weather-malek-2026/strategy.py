"""Permanent all-weather sleeve: medium- and short-term futures trend.

Paper: Malek, M. (2026), "Hold, Don't Time: The Case for Permanent All-weather
Allocations in Multi-strategy Funds", SSRN. doi:10.2139/ssrn.7825159
(meta.json marks the citation as unverified and the replication confidence as
low: the two sleeves are assumptions made from the abstract.)

Rules (meta.json "rules"):
1. Markets: the 21 futures listed in instruments. For each market, build a price
   index by compounding its daily returns over the available history (at most
   about 700 sessions). The rules are evaluated at every daily close.
2. A market is eligible when it has at least 253 sessions of history and a
   positive volatility estimate. N is the number of eligible markets.
3. Volatility of each market: standard deviation of its last 60 daily returns,
   multiplied by the square root of 252.
4. Sleeve A (medium-term trend): the signal is +1 if the market's price index is
   above its level 252 sessions earlier, -1 if below, and 0 if equal.
5. Sleeve B (short-term breakout): run a position state forward in time through
   the available history, starting flat at the 21st session. Each day compare the
   close of the price index with the highest and lowest closes of the previous 20
   sessions and of the previous 10 sessions, excluding today.
6. Sleeve B transitions: if the close is above the previous 20-session high, the
   state becomes long (+1). If it is below the previous 20-session low, the state
   becomes short (-1). Otherwise, a long position goes flat (0) if the close is
   below the previous 10-session low, and a short position goes flat if the close
   is above the previous 10-session high. In all other cases the state is
   unchanged.
7. Each sleeve's weight in a market is its signal multiplied by
   (0.20 / the market's volatility) / N.
8. The portfolio weight in each market is 50% of the sleeve A weight plus 50% of
   the sleeve B weight. Both sleeves are always held, with no switching based on
   any risk-appetite or regime signal.
9. If the sum of absolute portfolio weights exceeds 2, scale all weights down
   proportionally so that it equals 2. Ineligible markets have zero weight.

Implementation notes
* lookback = 700 sessions is the "available history" of rule 1.
* Each market uses only its own valid (non-missing) observations, so "sessions"
  are counted on those.
* Compounding daily returns from 1 gives close / first close. The index is
  computed in that form so that rounding in a running product cannot make two
  equal closes compare as unequal in the breakout tests.
* "Starting flat at the 21st session": the state is flat going into the 21st
  session, which is the first one with 20 previous closes and so the first one
  at which a transition can occur.
* The breakout state is rebuilt from the start of the window on every call, so
  no state is kept between calls.
* The standard deviation is the sample standard deviation.
* Full target weights are returned at every daily close.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

MIN_HISTORY = 253
VOL_WINDOW = 60
ANNUALISATION = 252.0
TREND_WINDOW = 252
ENTRY_WINDOW = 20
EXIT_WINDOW = 10
VOL_TARGET = 0.20
SLEEVE_A_SHARE = 0.50
SLEEVE_B_SHARE = 0.50
MAX_GROSS = 2.0


def _trend_signal(index: pd.Series) -> int:
    """Sleeve A: sign of the change in the index over TREND_WINDOW sessions."""
    latest = float(index.iloc[-1])
    earlier = float(index.iloc[-1 - TREND_WINDOW])
    if latest > earlier:
        return 1
    if latest < earlier:
        return -1
    return 0


def _breakout_state(index: pd.Series) -> int:
    """Sleeve B: run the breakout state machine through the whole window."""
    # shift(1) excludes today's close from each high and low.
    entry_high = index.rolling(ENTRY_WINDOW).max().shift(1).to_numpy()
    entry_low = index.rolling(ENTRY_WINDOW).min().shift(1).to_numpy()
    exit_high = index.rolling(EXIT_WINDOW).max().shift(1).to_numpy()
    exit_low = index.rolling(EXIT_WINDOW).min().shift(1).to_numpy()
    closes = index.to_numpy()

    state = 0
    for i in range(ENTRY_WINDOW, len(closes)):
        close = closes[i]
        if close > entry_high[i]:
            state = 1
        elif close < entry_low[i]:
            state = -1
        elif state == 1 and close < exit_low[i]:
            state = 0
        elif state == -1 and close > exit_high[i]:
            state = 0
    return state


class Strategy(BaseStrategy):
    universe = [
        "ES=F", "NQ=F",
        "ZN=F", "ZB=F",
        "CL=F", "NG=F",
        "GC=F", "SI=F", "HG=F",
        "ZC=F", "ZS=F", "ZW=F",
        "LE=F",
        "KT=F", "YO=F",
        "6E=F", "6J=F", "6B=F", "6A=F", "6C=F", "6S=F",
    ]
    rebalance = "D"
    lookback = 700

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        # {ticker: (price index, annualised volatility)} for eligible markets.
        eligible: dict[str, tuple[pd.Series, float]] = {}
        for ticker in self.universe:
            close = prices[ticker].dropna()
            if len(close) < MIN_HISTORY:
                continue
            index = close / close.iloc[0]
            returns = index.pct_change()
            vol = float(returns.iloc[-VOL_WINDOW:].std()) * math.sqrt(ANNUALISATION)
            if math.isfinite(vol) and vol > 0.0:
                eligible[ticker] = (index, vol)

        target = {ticker: 0.0 for ticker in self.universe}
        count = len(eligible)
        for ticker, (index, vol) in eligible.items():
            unit = (VOL_TARGET / vol) / count
            sleeve_a = _trend_signal(index) * unit
            sleeve_b = _breakout_state(index) * unit
            target[ticker] = float(SLEEVE_A_SHARE * sleeve_a + SLEEVE_B_SHARE * sleeve_b)

        gross = sum(abs(w) for w in target.values())
        if gross > MAX_GROSS:
            scale = MAX_GROSS / gross
            target = {ticker: w * scale for ticker, w in target.items()}
        return target
