"""MACD trend on large caps with GT-Score walk-forward period selection.

Paper: Sheppert, A. (2026), "The GT-Score: A Robust Objective Function for Reducing
Overfitting in Data-Driven Trading Strategies", Journal of Risk and Financial
Management 19(1), 60. doi:10.3390/jrfm19010060

Rules (meta.json "rules"):
1. Universe: at each yearly selection, take the 50 S&P 500 members with the largest
   market value on the selection date among those with a complete daily close history
   over that selection's training window. The list stays fixed for that selection. A
   stock that later leaves the index gets weight 0 and is not replaced (point-in-time
   ranking and no replacement are our choices).
2. Walk-forward: selection Y is made once a year, on the first session on or after
   31 January of year Y. Its training window is the four calendar years Y-4 to Y-1.
   Its periods are then traded for two years, until selection Y+2 replaces it, so the
   two latest selections are live at once, each with half of the portfolio. The first
   selection is 2020; until the 2021 selection it has the whole portfolio.
3. Signal, on adjusted daily closes: fast EMA and slow EMA of the close with smoothing
   2/(n+1), MACD line = fast EMA minus slow EMA, signal line = EMA of the MACD line
   over the signal period. Long after a close where the MACD line is above the signal
   line, flat (cash, no short) otherwise. EMAs run over all available history.
4. Random search: draw 25 parameter sets once with a fixed random seed of 42, each
   uniformly from integers fast 5-20, slow 21-60 and signal 5-15. Every stock and
   every selection evaluates these same 25 sets.
5. Training backtest for each stock and parameter set: each trade is one long spell,
   entered at the close of the session after the signal turns long and left at the
   close of the session after it turns flat; return = exit close / entry close - 1,
   without costs. A position already on at the start of the window is entered at the
   window's first close, and one still open is closed at its last close. N is the
   number of trades. A set with N below 50 gets an infinite loss.
6. Score inputs: mu and sigma are the mean and sample standard deviation of the N
   trade returns. mu_m = (last close / first close of the training window)^(1/N) - 1.
   z = (mu - mu_m) / (sigma / sqrt(N)). r2 is the R-squared of a linear regression of
   the cumulative sum of ln(1 + trade return) on the trade number 1..N.
   sigma_d = sqrt(mean of min(trade return, 0) squared).
7. GT-Score loss, lower is better: if z <= 0, 100 + 100*(1 - exp(-|z - 1|)); if
   0 < z <= 1, 100*(1 - exp(-|z - 1|)); if z > 1, -(mu * ln(z) * r2) /
   (sigma_d + 0.000001). Keep the set with the lowest loss (the first drawn on a tie).
   If all 25 sets have fewer than 50 trades, the stock stays in cash.
8. Portfolio: each of the 50 stocks in a live selection has a fixed slice of 1/50 of
   that selection's share, invested when its MACD signal is long and left in cash
   otherwise. A stock in both live selections gets the sum. Signals are checked at
   each daily close and traded at the next close. On days when no stock's signal or
   selection changes, return no change. No short positions or leverage.

Implementation notes
* No state is kept between calls, and the engine shows only today's members and market
  values. A past selection is therefore rebuilt on each decision date: the market value
  on the selection date is approximated as current market value * (close on the
  selection date / current close), ranked over today's members. This is exact on the
  selection date. Later it departs from rule 1: a stock that joined the index after the
  selection can enter the list, and one that left is in effect replaced by the next in
  rank. Updated share counts can also move stocks near rank 50.
* The validator forbids np.random, so the 25 sets come from a SplitMix64 generator
  with seed 42 (rejection sampling, so each integer is equally likely).
* A "complete" history has a close on the first and last sessions of the training
  window and no run of more than 5 missing sessions. Missing closes are forward filled.
* A set whose trade returns have zero dispersion also gets an infinite loss, and r2 is
  0 if the cumulative series is constant. Equal market values are ranked by ticker.
* "No change" compares which stocks are long in which selection today and on the
  previous session. Weights are always sent when nothing is held (including the first
  decision) and on selection dates. When sent, every slice is reset to its target.
* lookback = 1027 sessions: 2016-01-04 to 31 January 2020, the first selection.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

N_STOCKS = 50
TRAIN_YEARS = 4
LIVE_YEARS = 2
FIRST_SELECTION = 2020
SELECTION_MONTH = 1
SELECTION_DAY = 31
N_SETS = 25
SEED = 42
FAST_RANGE = (5, 20)
SLOW_RANGE = (21, 60)
SIGNAL_RANGE = (5, 15)
MIN_TRADES = 50
MAX_GAP = 5
MASK64 = (1 << 64) - 1


def _draw_parameters() -> tuple[tuple[int, int, int], ...]:
    """The 25 (fast, slow, signal) sets from a SplitMix64 stream seeded with SEED."""
    state = SEED
    sets = []
    for _ in range(N_SETS):
        draw = []
        for low, high in (FAST_RANGE, SLOW_RANGE, SIGNAL_RANGE):
            span = high - low + 1
            limit = (1 << 64) - (1 << 64) % span
            value = limit
            while value >= limit:
                state = (state + 0x9E3779B97F4A7C15) & MASK64
                value = state
                value = ((value ^ (value >> 30)) * 0xBF58476D1CE4E5B9) & MASK64
                value = ((value ^ (value >> 27)) * 0x94D049BB133111EB) & MASK64
                value = value ^ (value >> 31)
            draw.append(low + value % span)
        sets.append((draw[0], draw[1], draw[2]))
    return tuple(sets)


PARAMETERS = _draw_parameters()


def _selection_date(year: int) -> pd.Timestamp:
    return pd.Timestamp(year, SELECTION_MONTH, SELECTION_DAY)


def _complete(window: np.ndarray) -> np.ndarray:
    """Per column: priced on the first and last rows, with no long gap."""
    missing = np.isnan(window)
    count = np.vstack([np.zeros((1, window.shape[1]), dtype=int), np.cumsum(missing, axis=0)])
    run = MAX_GAP + 1
    long_gap = ((count[run:] - count[:-run]) == run).any(axis=0)
    return ~missing[0] & ~missing[-1] & ~long_gap


def _losses(held: np.ndarray, close: np.ndarray) -> np.ndarray:
    """GT-Score loss per stock for one parameter set over one training window.

    ``held[i]`` says whether the position is on from the close of session i
    (the signal of the session before); both arrays are sessions x stocks.
    """
    rows, stocks = held.shape
    padded = np.zeros((rows + 2, stocks), dtype=np.int8)
    padded[1:-1] = held
    step = np.diff(padded, axis=0).T
    stock, entry = np.nonzero(step == 1)
    _, leave = np.nonzero(step == -1)
    leave = np.minimum(leave, rows - 1)  # still open: closed at the last close
    ret = close[leave, stock] / close[entry, stock] - 1.0

    def total_by_stock(values: np.ndarray) -> np.ndarray:
        return np.bincount(stock, weights=values, minlength=stocks)

    n = np.bincount(stock, minlength=stocks)
    count = np.maximum(n, 1)
    mu = total_by_stock(ret) / count
    sigma = np.sqrt(total_by_stock((ret - mu[stock]) ** 2) / np.maximum(n - 1, 1))
    sigma_d = np.sqrt(total_by_stock(np.minimum(ret, 0.0) ** 2) / count)

    # R-squared of cumulative log return on trade number, stock by stock.
    running = np.concatenate([[0.0], np.cumsum(np.log1p(ret))])
    first = np.cumsum(n) - n
    y = running[1:] - running[first[stock]]
    k = np.arange(len(ret)) - first[stock] + 1
    dk = k - (n[stock] + 1) / 2.0
    dy = y - (total_by_stock(y) / count)[stock]
    sxx = total_by_stock(dk ** 2)
    syy = total_by_stock(dy ** 2)
    sxy = total_by_stock(dk * dy)
    varies = (syy > 1e-20) & (sxx > 0.0)
    r2 = np.where(varies, sxy ** 2 / np.where(varies, sxx * syy, 1.0), 0.0)

    valid = (n >= MIN_TRADES) & (sigma > 1e-12)
    benchmark = (close[-1] / close[0]) ** (1.0 / count) - 1.0
    z = np.where(valid, (mu - benchmark) / np.where(valid, sigma, 1.0) * np.sqrt(count), 0.0)
    penalty = 100.0 * (1.0 - np.exp(-np.abs(z - 1.0)))
    reward = -(mu * np.log(np.maximum(z, 1.0)) * r2) / (sigma_d + 0.000001)
    loss = np.where(z <= 0.0, 100.0 + penalty, np.where(z <= 1.0, penalty, reward))
    return np.where(valid, loss, np.inf)


class Strategy(BaseStrategy):
    universe = ["SP500_ACCOUNTS"]
    rebalance = "D"
    lookback = 1027
    expanding = True

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        date = prices.index[-1]
        latest = date.year if date >= _selection_date(date.year) else date.year - 1
        years = [y for y in range(latest - LIVE_YEARS + 1, latest + 1) if y >= FIRST_SELECTION]
        if not years:
            return {}

        filled = prices.ffill()
        caps = ctx.accounts.market_cap.reindex(prices.columns)
        picks = {y: self._select(prices, filled, caps, y) for y in years}
        names = sorted(set().union(*picks.values()))
        if not names:
            return {}
        now, before = self._signals(filled[names], picks)

        today = _selection_date(date.year)
        new_selection = date >= today and prices.index[-2] < today
        unchanged = all(np.array_equal(now[y], before[y]) for y in years)
        if ctx.holdings and not new_selection and unchanged:
            return None

        slice_weight = 1.0 / len(years) / N_STOCKS
        target: dict[str, float] = {}
        for year in years:
            for name, long in zip(picks[year], now[year]):
                if long:
                    target[name] = target.get(name, 0.0) + slice_weight
        return target

    def _select(self, prices: pd.DataFrame, filled: pd.DataFrame, caps: pd.Series, year: int) -> list[str]:
        """The largest members on the selection date with a complete training history."""
        start = prices.index.searchsorted(pd.Timestamp(year - TRAIN_YEARS, 1, 1))
        end = prices.index.searchsorted(pd.Timestamp(year, 1, 1))
        day = prices.index.searchsorted(_selection_date(year))
        value = caps * filled.iloc[day] / filled.iloc[-1]
        eligible = _complete(prices.iloc[start:end].to_numpy()) & np.isfinite(value.to_numpy()) & (value.to_numpy() > 0.0)
        ranked = value[eligible].sort_index().sort_values(ascending=False, kind="stable")
        return ranked.index[:N_STOCKS].tolist()

    def _signals(
        self, close: pd.DataFrame, picks: dict[int, list[str]]
    ) -> tuple[dict[int, np.ndarray], dict[int, np.ndarray]]:
        """For each selection, whether each stock is long today and on the previous session."""
        values = close.to_numpy()
        spans = sorted({span for fast, slow, _ in PARAMETERS for span in (fast, slow)})
        emas = {span: close.ewm(span=span, adjust=False).mean() for span in spans}

        columns = {y: close.columns.get_indexer(picks[y]) for y in picks}
        windows = {
            y: slice(
                close.index.searchsorted(pd.Timestamp(y - TRAIN_YEARS, 1, 1)),
                close.index.searchsorted(pd.Timestamp(y, 1, 1)),
            )
            for y in picks
        }
        best = {y: np.full(len(picks[y]), np.inf) for y in picks}
        now = {y: np.zeros(len(picks[y]), dtype=bool) for y in picks}
        before = {y: np.zeros(len(picks[y]), dtype=bool) for y in picks}

        for fast, slow, signal in PARAMETERS:
            macd = emas[fast] - emas[slow]
            above = (macd > macd.ewm(span=signal, adjust=False).mean()).to_numpy()
            lagged = np.zeros_like(above)
            lagged[1:] = above[:-1]
            for year, cols in columns.items():
                if len(cols) == 0:
                    continue
                window = windows[year]
                loss = _losses(lagged[window][:, cols], values[window][:, cols])
                better = loss < best[year]  # strict: the first drawn wins a tie
                best[year] = np.where(better, loss, best[year])
                now[year] = np.where(better, above[-1, cols], now[year])
                before[year] = np.where(better, above[-2, cols], before[year])
        return now, before
