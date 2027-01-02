"""Crypto cross-sectional momentum with 7, 14 and 28-day return ranks.

Paper: Dong, X. (2026), "Carry and Momentum in Cryptocurrency Perpetual Futures:
Funding Crowding, Structural Regimes, and Multi-Factor Portfolio Construction
(2020-2026)", Zenodo working paper. doi:10.5281/zenodo.25529039

Rules (meta.json "rules"):
1. Use the daily crypto calendar. On each day d, after the close, form target
   weights using only closing prices and volumes up to and including day d.
2. A coin is active on a day if it has a positive close and positive volume. It
   is eligible on day d if it is active on d, was active on at least 20 of the
   30 calendar days d-29 to d, and has closing prices on d-7, d-14 and d-28 (the
   last requirement is our choice).
3. Rank the eligible coins by their mean daily US-dollar volume over days d-29
   to d (mean over active days, our choice) and keep the 30 largest, or all of
   them if fewer than 30 are eligible.
4. For each kept coin compute the cumulative returns P(d)/P(d-k) - 1 for k = 7,
   14 and 28 days. For each k, rank the kept coins with tied values sharing
   their average rank, and map the ranks linearly to [-1, +1]:
   score = 2*(rank - 1)/(N - 1) - 1, with rank 1 for the lowest return and N the
   number of kept coins.
5. The momentum score of a coin is the simple average of its three rank scores,
   rounded to 12 decimals.
6. Form a quartile portfolio with Q = N/4 slots per side. The Q slots with the
   highest scores are long and the Q slots with the lowest scores are short,
   equal-weighted within each side, with +50% total long and -50% total short.
   Coins tied on a quartile boundary share the remaining slots equally as
   fractions. If N/4 is not a whole number, the boundary position gets the
   fractional slot (our choice).
7. Use seven overlapping tranches held for 7 days each: compute the quartile
   portfolio of rules 2-6 for each of the days d, d-1, ..., d-6, each with only
   the data available on that day, and average the seven weight vectors, netting
   long and short positions in the same coin.
8. Set to zero any coin that is not active on day d, then scale the positive
   weights to sum to +50% and the negative weights to sum to -50% (100% gross,
   dollar neutral; scaling the two sides separately is our choice). Rebalance to
   these targets every day. Hold all other coins at zero.

Implementation notes
* Rows of ``prices`` are calendar days, so lags are row offsets. The oldest
  tranche (d-6) needs volumes from d-35, hence lookback = 36.
* Yahoo's volume for -USD crypto pairs is already in US dollars, so it is not
  multiplied by the price.
* A missing or non-positive close or volume makes a day inactive. The closes on
  d-7, d-14 and d-28 must be positive; no volume is required on those days.
* Equal mean volumes at the 30th place are broken by ticker name.
* A tranche day with fewer than 4 eligible coins is empty; the average is over
  the non-empty tranches.
* If either side is empty after netting, the portfolio is all cash.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

VOLUME_DAYS = 30
MIN_ACTIVE_DAYS = 20
TOP_COINS = 30
RETURN_DAYS = (7, 14, 28)
SCORE_DECIMALS = 12
MIN_COINS = 4
TRANCHES = 7
SIDE_WEIGHT = 0.5
ZERO_TOLERANCE = 1e-12


def _average_ranks(values: np.ndarray) -> np.ndarray:
    """Ranks from 1 (lowest); tied values share their average rank."""
    below = (values[None, :] < values[:, None]).sum(axis=1)
    tied = (values[None, :] == values[:, None]).sum(axis=1)
    return below + (tied + 1) / 2.0


def _slot_share(score: np.ndarray, slots: float) -> np.ndarray:
    """Each coin's share of the top ``slots`` places; ties split them equally."""
    ahead = (score[None, :] > score[:, None]).sum(axis=1)
    tied = (score[None, :] == score[:, None]).sum(axis=1)
    overlap = np.clip(np.minimum(ahead + tied, slots) - ahead, 0.0, None)
    return overlap / tied


def _quartile_portfolio(
    close: np.ndarray, volume: np.ndarray, active: np.ndarray, names: np.ndarray, day: int
) -> np.ndarray | None:
    """Rules 2-6 for row ``day``; None if too few coins are eligible."""
    window = slice(day - VOLUME_DAYS + 1, day + 1)
    days_active = active[window].sum(axis=0)
    eligible = active[day] & (days_active >= MIN_ACTIVE_DAYS)
    for lag in RETURN_DAYS:
        eligible &= np.isfinite(close[day - lag]) & (close[day - lag] > 0.0)
    candidates = np.flatnonzero(eligible)
    if len(candidates) < MIN_COINS:
        return None

    traded = np.where(active[window][:, candidates], volume[window][:, candidates], 0.0)
    mean_volume = traded.sum(axis=0) / days_active[candidates]
    kept = candidates[np.lexsort((names[candidates], -mean_volume))][:TOP_COINS]
    count = len(kept)

    score = np.zeros(count)
    for lag in RETURN_DAYS:
        returns = close[day, kept] / close[day - lag, kept] - 1.0
        score += 2.0 * (_average_ranks(returns) - 1.0) / (count - 1) - 1.0
    score = np.round(score / len(RETURN_DAYS), SCORE_DECIMALS)

    slots = count / 4.0
    portfolio = np.zeros(close.shape[1])
    portfolio[kept] = SIDE_WEIGHT * (_slot_share(score, slots) - _slot_share(-score, slots)) / slots
    return portfolio


class Strategy(BaseStrategy):
    universe = [
        "BTC-USD", "ETH-USD", "XRP-USD", "BCH-USD", "LTC-USD", "ADA-USD", "XLM-USD",
        "EOS-USD", "TRX-USD", "XMR-USD", "DASH-USD", "ETC-USD", "NEO-USD", "ZEC-USD",
        "DOGE-USD", "BNB-USD", "LINK-USD", "XEM-USD", "QTUM-USD", "WAVES-USD", "OMG-USD",
        "LSK-USD", "BAT-USD", "ZRX-USD", "KNC-USD", "MANA-USD", "MKR-USD", "DCR-USD",
        "XTZ-USD", "ENJ-USD", "SC-USD", "DGB-USD", "BTG-USD", "BTS-USD", "CVC-USD",
    ]
    rebalance = "D"
    lookback = 36
    fields = ["volume"]

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        close = prices.to_numpy(dtype=float)
        volume = ctx.bars["volume"][prices.columns].to_numpy(dtype=float)
        active = np.isfinite(close) & (close > 0.0) & np.isfinite(volume) & (volume > 0.0)
        names = np.array(prices.columns, dtype=str)

        last = len(prices) - 1
        first = max(last - TRANCHES + 1, VOLUME_DAYS - 1)
        portfolios = [
            _quartile_portfolio(close, volume, active, names, day) for day in range(first, last + 1)
        ]
        filled = [p for p in portfolios if p is not None]
        if not filled:
            return {}

        target = np.mean(filled, axis=0)
        target[~active[last]] = 0.0
        target[np.abs(target) < ZERO_TOLERANCE] = 0.0

        long_total = float(target[target > 0.0].sum())
        short_total = float(-target[target < 0.0].sum())
        if long_total <= 0.0 or short_total <= 0.0:
            return {}
        scaled = np.where(target > 0.0, target / long_total, target / short_total) * SIDE_WEIGHT
        return {ticker: float(w) for ticker, w in zip(prices.columns, scaled) if w != 0.0}
