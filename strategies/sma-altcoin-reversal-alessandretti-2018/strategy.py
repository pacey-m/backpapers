"""Altcoin reversal to a moving average, measured in Bitcoin.

Paper: Alessandretti, L., ElBahrawy, A., Aiello, L. M. and Baronchelli, A.
(2018), "Anticipating cryptocurrency prices using machine learning",
Complexity. doi:10.1155/2018/8983590 (arXiv:1805.08550)

Rules (meta.json "rules"):
1. Universe: the 22 altcoins listed (every instrument except BTC-USD). Each
   coin's price in Bitcoin is its USD close divided by the BTC-USD close of the
   same day. Bitcoin itself is never selected.
2. A coin is eligible on day d if its first available price is more than 50 days
   before d and its reported daily trading volume in USD on day d is above
   100,000.
3. Forecast for a window of w days: the average of the coin's last w daily
   Bitcoin prices, day d included. The predicted return is that average divided
   by the day-d Bitcoin price, minus 1. Only coins with a predicted return above
   zero can be bought.
4. Candidate parameters: every window w from 2 to 29 days, and every number of
   coins n from 1 to 22 (the range of n is our choice).
5. For a given (w, n), the day-d portfolio holds, in equal weights, the n
   eligible coins with the highest positive predicted returns. If fewer than n
   coins qualify, the capital is split equally among those that do (our choice).
   If none qualifies, it holds nothing and that day's return is zero.
6. On each day d, for every (w, n) compute the daily returns in Bitcoin that its
   portfolio would have earned on all days from 2016-01-01 up to d (selected at
   one day's close, measured to the next day's close, without costs). Take the
   (w, n) with the highest Sharpe ratio, defined as the mean of these returns
   divided by their standard deviation (expanding window). Ties go to the
   smallest w, then the smallest n (our choice).
7. Target weights: split +100% of NAV equally among the coins selected by the
   chosen (w, n) on day d, and hold -100% in BTC-USD, which reproduces a return
   measured in Bitcoin (the short BTC leg is our way of expressing it). If no
   coin is selected, all weights are zero.
8. Recompute and rebalance every calendar day; positions are meant to be held for
   one day.

Implementation notes
* expanding = True: the engine passes every row since the first day on which all
  instruments are priced. That is later than 2016-01-01 for this universe, so
  the simulated history of rule 6 starts at the first row passed in (or at
  2016-01-01, whichever is later).
* A coin's "first available price" is its first price in the rows passed in. For
  a coin with older data than the window, its age is therefore understated
  during the first 50 days of the window.
* Yahoo volume for -USD crypto pairs is already in USD, so it is not multiplied
  by the price.
* A coin with a missing price or volume on day d is not eligible that day. A
  moving average needs all w prices. A held coin with no price on the following
  day earns 0 in the simulated history.
* The simulated history uses the paper's timing (selected at close j-1, return
  from j-1 to j), not the engine's execution lag. Days with an empty portfolio
  count as zero returns.
* The Sharpe ratio uses the sample standard deviation (ddof=1), not annualised.
  Pairs with zero standard deviation are skipped; if none is defined, nothing is
  held.
* Equal predicted returns are ranked in universe order.
* The long weights sum to a hair under 1 so that floating-point rounding cannot
  push gross exposure above 2.
* lookback = 53 days: a coin must be more than 50 days old, and one simulated
  return after that is needed before a first choice can be made.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

BENCHMARK = "BTC-USD"
COINS = [
    "ETH-USD", "XRP-USD", "LTC-USD", "BCH-USD", "ADA-USD", "XLM-USD", "EOS-USD", "TRX-USD",
    "XMR-USD", "DASH-USD", "ETC-USD", "NEO-USD", "ZEC-USD", "DOGE-USD", "BNB-USD", "LINK-USD",
    "XEM-USD", "LSK-USD", "STEEM-USD", "BTS-USD", "WAVES-USD", "DCR-USD",
]
MIN_AGE_DAYS = 50
MIN_VOLUME_USD = 100_000.0
WINDOWS = range(2, 30)
HISTORY_START = pd.Timestamp("2016-01-01")
ROUNDING_MARGIN = 1e-12


class Strategy(BaseStrategy):
    universe = [BENCHMARK, *COINS]
    rebalance = "D"
    lookback = 53
    expanding = True
    fields = ["volume"]

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        dates = prices.index
        # Simulated returns are dated by the day they end; row j selects, row j+1 ends.
        rows = np.flatnonzero(dates[1:] >= HISTORY_START)
        if len(rows) < 2:
            return {}

        usd = prices[COINS].to_numpy(dtype=float)
        usd = np.where(usd > 0.0, usd, np.nan)
        btc = prices[BENCHMARK].to_numpy(dtype=float)
        btc = np.where(btc > 0.0, btc, np.nan)
        in_btc = usd / btc[:, None]
        volume = ctx.bars["volume"][COINS].to_numpy(dtype=float)

        priced = ~np.isnan(usd)
        day = np.asarray((dates - dates[0]).days)
        first_day = day[priced.argmax(axis=0)]
        old_enough = priced.any(axis=0) & (day[:, None] - first_day > MIN_AGE_DAYS)
        eligible = old_enough & priced & (volume > MIN_VOLUME_USD)

        next_return = np.zeros_like(in_btc)
        next_return[:-1] = np.nan_to_num(in_btc[1:] / in_btc[:-1] - 1.0, nan=0.0)

        sizes = np.arange(1, len(COINS) + 1)
        sharpe = np.full((len(WINDOWS), len(COINS)), -np.inf)
        latest_order = np.zeros((len(WINDOWS), len(COINS)), dtype=int)
        latest_count = np.zeros(len(WINDOWS), dtype=int)
        total = in_btc.copy()
        for i, window in enumerate(WINDOWS):
            lagged = np.full_like(in_btc, np.nan)
            lagged[window - 1:] = in_btc[:-(window - 1)]
            total = total + lagged  # sum of the last `window` prices; NaN if any is missing
            predicted = total / window / in_btc - 1.0

            buyable = eligible & (predicted > 0.0)
            order = np.argsort(np.where(buyable, -predicted, np.inf), axis=1, kind="stable")
            count = buyable.sum(axis=1)
            ranked = np.take_along_axis(np.where(buyable, next_return, 0.0), order, axis=1)
            held = np.maximum(np.minimum(sizes, count[:, None]), 1)
            returns = (np.cumsum(ranked, axis=1) / held)[rows]

            mean = returns.mean(axis=0)
            std = returns.std(axis=0, ddof=1)
            defined = std > 0.0
            sharpe[i, defined] = mean[defined] / std[defined]
            latest_order[i] = order[-1]
            latest_count[i] = count[-1]

        if not np.isfinite(sharpe).any():
            return {}
        # argmax takes the first maximum: smallest window, then smallest n.
        best_window, best_size = np.unravel_index(np.argmax(sharpe), sharpe.shape)
        n_held = min(int(best_size) + 1, int(latest_count[best_window]))
        if n_held == 0:
            return {}

        share = (1.0 - ROUNDING_MARGIN) / n_held
        target = {COINS[int(j)]: share for j in latest_order[best_window, :n_held]}
        target[BENCHMARK] = -1.0
        return target
