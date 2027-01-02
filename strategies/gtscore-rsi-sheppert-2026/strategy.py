"""RSI reversal on large caps with GT-Score walk-forward threshold selection.

Paper: Sheppert, A. (2026), "The GT-Score: A Robust Objective Function for Reducing
Overfitting in Data-Driven Trading Strategies", Journal of Risk and Financial
Management 19(1), 60. doi:10.3390/jrfm19010060

Rules (meta.json "rules"):
1. Stock selection: on the last NYSE session of each calendar year (the first is the
   last session of 2019), take the 50 largest current S&P 500 members by market value
   among those with adjusted closes over the whole 4-year training window ending that
   day.
2. Signal per stock: Wilder's RSI on adjusted daily closes, period 14. A stock not held
   is bought when RSI is below the oversold level; a held stock is sold when RSI is
   above the overbought level; otherwise unchanged. Long only, no shorts or stops. A
   signal seen at a close is traded at the next session's close.
3. Walk-forward timing: the training window is the 4 calendar years ending on the
   selection date. The thresholds are traded only from the first session at least 30
   calendar days after that date (the embargo), starting with no position.
4. Random search: 25 pairs drawn once, uniformly, seed 42: oversold an integer 15 to
   45, overbought an integer 55 to 85. The same pairs are tried for every stock and
   year, and each stock gets its own winner.
5. Training backtest of each pair on each stock: no costs, fills at the next close, any
   open trade closed at the window's last close. N = completed round trips, their
   returns are the observations. mu = mean, sigma = sample standard deviation,
   sigma_d = sqrt(mean(min(return, 0)^2)), mu_m = (1 + B)^(1/N) - 1 with B the
   stock's buy-and-hold return over the window, r2 = R-squared of a straight-line fit
   of cumulative log equity after each trade on the trade number.
6. GT-Score loss (lower is better): z = (mu - mu_m) / (sigma / sqrt(N)). If z > 1,
   loss = -(mu * ln(z) * r2) / (sigma_d + 0.000001). If 0 < z <= 1,
   loss = 100 * (1 - exp(-|z - 1|)). If z <= 0, loss = 100 + 100 * (1 - exp(-|z - 1|)).
   The lowest loss is chosen (first drawn wins ties).
7. A pair with fewer than 50 round trips has 1,000,000 added to its loss. A pair with
   fewer than 2 round trips or zero sigma is never chosen; a stock with no scorable
   pair stays in cash that year.
8. Each year's stocks and thresholds are traded for 2 years from their start date, then
   dropped. Two live groups get half the capital each; a single group gets all of it.
9. Each group's 50 stocks have fixed slots of 1/50 of the group's capital, invested
   when long, else cash; a stock in both groups gets the sum. A stock that has left the
   index is sold and its slot stays in cash. Trade only when a position or group
   changes, otherwise return no change.

Implementation notes
* No state is kept between calls, and only the decision date's members are visible.
  Each live group is therefore rebuilt on every call FROM TODAY'S MEMBERS. Market
  value at the selection date is approximated as today's market value times
  price_then / price_today. This departs from rules 1 and 9: members that have since
  left the index are not ranked (the next stock takes their place instead of the slot
  staying in cash), later joiners can be ranked, and the set can change at the margin
  from one day to the next.
* Thresholds are optimised on prices up to the selection date only.
* Each ticker is one member, so two share classes of a company can both be selected.
* Positions are rebuilt by running the signal from the group's start date: a stock is
  long if its latest signal since then was a buy.
* RSI is seeded with the simple mean of the first 14 changes of the available history;
  RSI = 100 when the average loss is 0.
* The 25 pairs reproduce numpy's RandomState(42).randint (oversold then overbought for
  each pair) with a local Mersenne Twister, because np.random is not allowed.
* A group "ends" when the group two years younger starts. On a day the live groups
  change, all positions are set to target. On other days only stocks whose target
  changed (or that are not yet held) are traded; the rest are kept.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

RSI_PERIOD = 14
TRAIN_YEARS = 4
EMBARGO = pd.Timedelta(days=30)
FIRST_GROUP = 2020          # selected on the last session of 2019
GROUPS_LIVE = 2
SLOTS = 50
PAIR_COUNT = 25
SEED = 42
OVERSOLD_MIN = 15
OVERBOUGHT_MIN = 55
LEVEL_SPAN = 30             # oversold 15..45, overbought 55..85
MIN_TRADES = 50
PENALTY = 1_000_000.0


def _mt19937_words(seed: int) -> list[int]:
    """The first 624 outputs of the MT19937 generator seeded with ``seed``."""
    key = [seed]
    for i in range(1, 624):
        key.append((1812433253 * (key[-1] ^ (key[-1] >> 30)) + i) & 0xFFFFFFFF)
    for i in range(624):
        y = (key[i] & 0x80000000) | (key[(i + 1) % 624] & 0x7FFFFFFF)
        key[i] = key[(i + 397) % 624] ^ (y >> 1) ^ (0x9908B0DF if y & 1 else 0)
    words = []
    for y in key:
        y ^= y >> 11
        y ^= (y << 7) & 0x9D2C5680
        y ^= (y << 15) & 0xEFC60000
        y ^= y >> 18
        words.append(y)
    return words


def _draw_levels() -> tuple[np.ndarray, np.ndarray]:
    """The 25 (oversold, overbought) pairs, in the order drawn."""
    # Bounded integers by masked rejection: keep 5 bits, reject values above 30.
    offsets = [w & 31 for w in _mt19937_words(SEED) if (w & 31) <= LEVEL_SPAN]
    drawn = offsets[: 2 * PAIR_COUNT]
    return OVERSOLD_MIN + np.array(drawn[0::2]), OVERBOUGHT_MIN + np.array(drawn[1::2])


LOWS, HIGHS = _draw_levels()


def _rsi(close: pd.DataFrame) -> np.ndarray:
    """Wilder's RSI of every column (NaN until 14 changes are available)."""
    change = close.ffill().diff()
    count = change.notna().cumsum()
    averages = []
    for moves in (change.clip(lower=0.0), (-change).clip(lower=0.0)):
        seed = moves.rolling(RSI_PERIOD).mean().where(count == RSI_PERIOD)
        seeded = moves.where(count > RSI_PERIOD, seed)
        averages.append(seeded.ewm(alpha=1.0 / RSI_PERIOD, adjust=False).mean().to_numpy())
    gain, loss = averages
    ratio = gain / np.where(loss == 0.0, 1.0, loss)
    return np.where(loss == 0.0, 100.0, 100.0 - 100.0 / (1.0 + ratio))


def _long_state(buy: np.ndarray, sell: np.ndarray) -> np.ndarray:
    """True where the latest signal so far (along axis 0) is a buy."""
    row = np.arange(1, len(buy) + 1, dtype=np.int32).reshape((-1,) + (1,) * (buy.ndim - 1))
    last_buy = np.maximum.accumulate(np.where(buy, row, 0), axis=0)
    last_sell = np.maximum.accumulate(np.where(sell, row, 0), axis=0)
    return last_buy > last_sell


def _choose_pairs(close: np.ndarray, rsi: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Best pair per stock on the training window, and whether any pair was scorable."""
    n, stocks = close.shape
    size = PAIR_COUNT * stocks
    state = _long_state(rsi[:, None, :] < LOWS[None, :, None], rsi[:, None, :] > HIGHS[None, :, None])

    # Position after each day's fill; the extra last row closes any open trade.
    position = np.zeros((n + 1, PAIR_COUNT, stocks), dtype=bool)
    position[1:n] = state[:-1]
    position = np.moveaxis(position, 0, 2)
    pair, stock, buy_row = np.nonzero(position[..., 1:] & ~position[..., :-1])
    sell_row = np.nonzero(position[..., :-1] & ~position[..., 1:])[2]
    fill = np.vstack([close, close[-1:]])
    returns = fill[sell_row + 1, stock] / fill[buy_row + 1, stock] - 1.0
    combo = pair * stocks + stock  # trades are ordered by combo, then time

    count = np.bincount(combo, minlength=size)
    safe = np.maximum(count, 1)
    mu = np.bincount(combo, weights=returns, minlength=size) / safe
    sigma = np.sqrt(np.bincount(combo, weights=(returns - mu[combo]) ** 2, minlength=size)
                    / np.maximum(count - 1, 1))
    sigma_d = np.sqrt(np.bincount(combo, weights=np.minimum(returns, 0.0) ** 2, minlength=size) / safe)

    # R-squared of cumulative log equity on the trade number.
    total = np.cumsum(np.log1p(returns))
    first_trade = np.cumsum(count) - count
    before = np.concatenate([[0.0], total])
    equity = total - before[first_trade[combo]]
    number = np.arange(len(returns)) - first_trade[combo] + 1
    dx = number - (count[combo] + 1) / 2.0
    dy = equity - (np.bincount(combo, weights=equity, minlength=size) / safe)[combo]
    sxy = np.bincount(combo, weights=dx * dy, minlength=size)
    sxx = np.bincount(combo, weights=dx * dx, minlength=size)
    syy = np.bincount(combo, weights=dy * dy, minlength=size)
    r2 = np.where(syy > 1e-20, sxy ** 2 / np.where(sxx * syy > 0.0, sxx * syy, 1.0), 0.0)

    hold = np.tile(np.log(close[-1] / close[0]), PAIR_COUNT)
    mu_m = np.expm1(hold / safe)
    scorable = (count >= 2) & (sigma > 1e-12)
    z = np.where(scorable, (mu - mu_m) / (np.where(scorable, sigma, 1.0) / np.sqrt(safe)), 0.0)
    tail = 100.0 * (1.0 - np.exp(-np.abs(z - 1.0)))
    good = -(mu * np.log(np.where(z > 1.0, z, 1.0)) * r2) / (sigma_d + 0.000001)
    loss = np.where(z > 1.0, good, np.where(z > 0.0, tail, 100.0 + tail))
    loss = loss + np.where(count < MIN_TRADES, PENALTY, 0.0)
    loss = np.where(scorable, loss, np.inf).reshape(PAIR_COUNT, stocks)
    return np.argmin(loss, axis=0), np.isfinite(loss.min(axis=0))


def _latest_group(dates: pd.DatetimeIndex, row: int) -> int:
    """The year of the youngest group that has started by ``dates[row]``."""
    date = dates[row]
    previous_year = dates[dates.year == date.year - 1]
    if len(previous_year) and date >= previous_year[-1] + EMBARGO:
        return int(date.year)
    return int(date.year) - 1


def _group_positions(
    prices: pd.DataFrame, market_cap: pd.Series, year: int
) -> tuple[list[str], np.ndarray, np.ndarray]:
    """A group's stocks and which are long at the decision date and the session before."""
    dates = prices.index
    selection = int((dates.year < year).sum()) - 1
    first = int((dates.year < year - TRAIN_YEARS).sum())
    window = prices.iloc[first : selection + 1]

    cap = market_cap.reindex(prices.columns) * window.iloc[-1] / prices.iloc[-1]
    eligible = cap[window.notna().all() & np.isfinite(cap) & (cap > 0.0)]
    ranked = eligible.sort_index().sort_values(ascending=False, kind="stable")
    tickers = list(ranked.index[:SLOTS])
    if not tickers:
        empty = np.zeros(0, dtype=bool)
        return tickers, empty, empty

    close = prices[tickers]
    rsi = _rsi(close)
    train = slice(first, selection + 1)
    best, valid = _choose_pairs(close.iloc[train].to_numpy(), rsi[train])

    start = int(dates.searchsorted(dates[selection] + EMBARGO))
    live = rsi[start:]
    state = _long_state(live < LOWS[best], live > HIGHS[best]) & valid
    long_now = state[-1]
    long_before = state[-2] if len(state) > 1 else np.zeros(len(tickers), dtype=bool)
    return tickers, long_now, long_before


class Strategy(BaseStrategy):
    universe = ["SP500_ACCOUNTS"]
    rebalance = "D"
    lookback = 1000  # about the 4-year training window
    expanding = True

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float | None] | None:
        dates = prices.index
        today = len(dates) - 1
        latest = _latest_group(dates, today)
        groups_changed = latest != _latest_group(dates, today - 1)
        years = [
            year
            for year in range(latest - GROUPS_LIVE + 1, latest + 1)
            if year >= FIRST_GROUP and dates[0].year <= year - TRAIN_YEARS
        ]
        if not years:
            return {}

        slot = 1.0 / (len(years) * SLOTS)
        target: dict[str, float] = {}
        previous: dict[str, float] = {}
        for year in years:
            tickers, long_now, long_before = _group_positions(prices, ctx.accounts.market_cap, year)
            for ticker, now, before in zip(tickers, long_now, long_before):
                if now:
                    target[ticker] = target.get(ticker, 0.0) + slot
                if before:
                    previous[ticker] = previous.get(ticker, 0.0) + slot

        if groups_changed:
            return dict(target)

        orders: dict[str, float | None] = {}
        trade = any(ticker not in target for ticker in ctx.holdings)
        for ticker, weight in target.items():
            if ticker in ctx.holdings and previous.get(ticker) == weight:
                orders[ticker] = None
            else:
                orders[ticker] = weight
                trade = True
        return orders if trade else None
