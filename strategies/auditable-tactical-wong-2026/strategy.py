"""State-based tactical allocation with fast de-risking and slow re-risking.

Paper: WONG Ping Kuen and Tong, W. H. S. (2026), "Auditable Tactical Allocation
Systems: Preregistered Recursive Walk-Forward Protocol", OSF Preprints.
doi:10.17605/osf.io/79zuh

Rules (meta.json "rules"):
1. Decide on the last session of each week, using adjusted daily closes up to
   and including that day.
2. Trend indicator: up if SPY's close is above its 200-session simple moving
   average (including the current close), otherwise down.
3. Volatility indicator: compute SPY's 20-session realised volatility (standard
   deviation of daily simple returns times sqrt(252)) for each session. It is
   high if today's value is above the median of the last 504 daily values of
   that series (including today), otherwise low.
4. Raw state of a decision date: 2 (growth) if the trend is up and volatility is
   low; 0 (defensive) if the trend is down and volatility is high; 1 (balanced)
   otherwise.
5. Held state: the minimum of the raw states on the current weekly decision date
   and the three preceding weekly decision dates (the last session of each of
   those weeks), each computed with data up to that date only. A worse state
   therefore applies immediately, while a better one applies only after four
   consecutive weeks at or above it.
6. Growth book (state 2): SPY 35%, EFA 20%, EEM 10%, VNQ 10%, DBC 10%, IEF 15%.
7. Balanced book (state 1): SPY 20%, EFA 10%, IEF 30%, GLD 15%, SHY 25%.
8. Defensive book (state 0): IEF 30%, TLT 10%, GLD 20%, SHY 40%. It holds no
   equities.
9. Momentum control: for every ETF in the chosen book other than SHY, compute
   its 252-session total return (close today divided by the close 252 sessions
   earlier, minus 1). If it is not greater than SHY's 252-session return, move
   that ETF's whole weight to SHY.
10. Volatility control: apply the resulting weights to the last 60 daily returns
    of each ETF (weights held constant), and annualise the standard deviation of
    that portfolio return series with sqrt(252). If it exceeds 10%, multiply
    every non-SHY weight by 10% divided by that volatility and add the freed
    weight to SHY.
11. No leverage and no short positions: the weights are non-negative and sum to
    100%. SHY is the defensive holding in place of cash.

Implementation notes
* Weekly decision dates are the last session present in each Monday-to-Sunday
  (ISO) week of the window. The current date is its week's last row, so it is
  always the latest of the four (also on the engine's forced initial decision).
* Standard deviations are sample standard deviations (ddof = 1).
* The volatility median uses the last 504 values available at each date. If
  fewer than 504 exist it uses those, requiring at least 252; if any of the four
  dates has fewer, the portfolio is 100% SHY.
* The held state is recomputed from prices on every call, so nothing is stored.
* lookback = 600 sessions covers the 523 closes behind 504 volatility values
  plus the three earlier weeks.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

TREND_WINDOW = 200
VOL_WINDOW = 20
MEDIAN_WINDOW = 504
MIN_VOL_VALUES = 252
CONFIRM_WEEKS = 4
MOMENTUM_WINDOW = 252
RISK_WINDOW = 60
VOL_CAP = 0.10
ANNUAL_SESSIONS = 252
SAFE = "SHY"

BOOKS = {
    2: {"SPY": 0.35, "EFA": 0.20, "EEM": 0.10, "VNQ": 0.10, "DBC": 0.10, "IEF": 0.15},
    1: {"SPY": 0.20, "EFA": 0.10, "IEF": 0.30, "GLD": 0.15, "SHY": 0.25},
    0: {"IEF": 0.30, "TLT": 0.10, "GLD": 0.20, "SHY": 0.40},
}


class Strategy(BaseStrategy):
    universe = ["SPY", "EFA", "EEM", "VNQ", "DBC", "IEF", "TLT", "GLD", "SHY"]
    rebalance = "W"
    lookback = 600

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        state = self._held_state(prices)
        if state is None:
            return {t: (1.0 if t == SAFE else 0.0) for t in self.universe}

        target = {t: BOOKS[state].get(t, 0.0) for t in self.universe}

        # Momentum control: assets that do not beat SHY move to SHY.
        momentum = prices.iloc[-1] / prices.iloc[-(MOMENTUM_WINDOW + 1)] - 1.0
        for ticker in self.universe:
            if ticker == SAFE or target[ticker] == 0.0:
                continue
            if not momentum[ticker] > momentum[SAFE]:
                target[SAFE] += target[ticker]
                target[ticker] = 0.0

        # Volatility control: scale down everything but SHY.
        returns = prices[self.universe].iloc[-(RISK_WINDOW + 1):].pct_change().iloc[1:]
        portfolio = returns.mul(pd.Series(target), axis=1).sum(axis=1)
        vol = float(portfolio.std()) * math.sqrt(ANNUAL_SESSIONS)
        if vol > VOL_CAP:
            scale = VOL_CAP / vol
            for ticker in self.universe:
                if ticker == SAFE:
                    continue
                freed = target[ticker] * (1.0 - scale)
                target[ticker] -= freed
                target[SAFE] += freed

        return {t: float(target[t]) for t in self.universe}

    def _held_state(self, prices: pd.DataFrame) -> int | None:
        """Minimum raw state over the last four weekly decision dates."""
        spy = prices["SPY"]
        sma = spy.rolling(TREND_WINDOW).mean()
        realised = spy.pct_change().rolling(VOL_WINDOW).std() * math.sqrt(ANNUAL_SESSIONS)
        realised = realised.dropna()

        dates = prices.index.to_series()
        week_ends = dates.groupby(prices.index.to_period("W")).last()

        states = []
        for date in week_ends.iloc[-CONFIRM_WEEKS:]:
            history = realised.loc[:date]
            if len(history) < MIN_VOL_VALUES:
                return None
            trend_up = bool(spy.loc[date] > sma.loc[date])
            vol_high = bool(history.iloc[-1] > history.iloc[-MEDIAN_WINDOW:].median())
            if trend_up and not vol_high:
                states.append(2)
            elif not trend_up and vol_high:
                states.append(0)
            else:
                states.append(1)
        return min(states)
