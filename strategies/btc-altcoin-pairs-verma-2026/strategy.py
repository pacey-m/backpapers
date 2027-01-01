"""Bitcoin versus altcoin pairs trading.

Paper: Verma, A. K. and Barkam, S. (2026), "The Cost of Waiting When Mean
Reversion Fails to Pay What Investors Capture after Execution and Costs".
arXiv:2612.49486

Rules (meta.json "rules"):
1. Trade nine pairs of Bitcoin (BTC-USD, the first asset) with one other coin
   (the second asset): ETH, XRP, BCH, ADA, LTC, NEM (XEM), XLM, NEO and DASH,
   all against USD. These stand for the nine largest non-Bitcoin coins of
   January 2018 (the paper does not name them; the identification is ours, with
   DASH used in place of IOTA for lack of price history). Use daily UTC closes;
   every calendar day is a session.
2. For each calendar year Y and each pair, fix a hedge slope h: the OLS slope
   (with intercept) of the coin's daily simple returns on Bitcoin's daily simple
   returns, using closes dated 1 July to 31 December of year Y-1 (our choice of
   window). A pair can open trades in year Y only if that window holds at least
   150 daily returns for both assets and h is positive (our choice). The same h
   is used for every signal of year Y.
3. On day t, compute for a pair the gap
   g = (h * ln(BTC close) - ln(coin close)) / (1 + h). The score is
   z = (g_t - mean) / standard deviation, where the mean and sample standard
   deviation (our choice) are those of the gap over the 60 days before t,
   excluding t, all computed with the same h. These 60 days may reach into the
   previous year.
4. A flat pair opens a position at the close of day t if z > 2 or z < -2, using
   the h of the current year. If z > 2, go long the coin and short Bitcoin. If
   z < -2, go long Bitcoin and short the coin. The engine executes at the next
   day's close.
5. An open position keeps the h of the year of its signal day for its whole
   life, including across New Year, and its score is computed with that h. It is
   closed when the score returns to zero, that is when the gap meets its moving
   average: a long-coin position closes on the first day with z <= 0, a
   long-Bitcoin position on the first day with z >= 0. There is no stop-loss, no
   time limit and no year-end closing. The one exception, forced by the engine's
   limited history (our choice): a position whose signal was in the previous
   year and is still open on 15 May is closed on that day. A pair holds at most
   one position at a time and can open again only after the earlier one has been
   closed.
6. Each pair gets an equal slice of 1/9 of NAV at full size (our choice). An
   open position puts h/(1+h) of the slice in Bitcoin and 1/(1+h) in the coin,
   on opposite sides, with the h of that trade. Bitcoin's target weight is the
   sum over all pairs. Slices of flat or untradable pairs stay in cash. Targets
   are reset only on days when at least one pair opens or closes; on other days
   return no change.

Implementation notes
* A pair's state comes from the engine's positions: the sign of the coin's
  weight gives the side (positive = long coin, short BTC). The signal day is the
  day before the entry date, and the trade's h is that of the signal day's year.
  The BTC position is the net of all pairs and is not used for state.
* A coin with no price on day t, or with an identical close on the last 5 or
  more days, is treated as dead: no new signal, and any open position in the
  pair is closed. A position whose h can no longer be computed is also closed.
* Missing closes are never forward-filled. The regression uses only days on
  which both returns exist (at least 150 of them).
* The score needs at least 55 valid gap values among the 60 days. With fewer,
  or with a zero standard deviation, there is no signal (an open position is
  kept).
* A pair closed in one call is not reopened in the same call.
* lookback = 700 days reaches back to 1 July of year Y-2 until 15 May of year Y,
  which covers the h of a trade carried over from year Y-1.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

BITCOIN = "BTC-USD"
COINS = [
    "ETH-USD",
    "XRP-USD",
    "BCH-USD",
    "ADA-USD",
    "LTC-USD",
    "XEM-USD",
    "XLM-USD",
    "NEO-USD",
    "DASH-USD",
]
SLICE = 1.0 / 9.0
ENTRY_Z = 2.0
SCORE_WINDOW = 60
MIN_SCORE_VALUES = 55
MIN_RETURNS = 150
HEDGE_START_MONTH = 7
STALE_DAYS = 5
EXPIRY_MONTH_DAY = (5, 15)


def _hedge_slope(btc: pd.Series, coin: pd.Series, year: int) -> float | None:
    """h for signals of ``year``: from July-December closes of the year before."""
    in_window = (btc.index.year == year - 1) & (btc.index.month >= HEDGE_START_MONTH)
    closes = pd.DataFrame({"btc": btc[in_window], "coin": coin[in_window]})
    returns = (closes / closes.shift(1) - 1.0).dropna()
    if len(returns) < MIN_RETURNS:
        return None
    x = returns["btc"] - returns["btc"].mean()
    y = returns["coin"] - returns["coin"].mean()
    sum_xx = float((x * x).sum())
    if not sum_xx > 0.0:
        return None
    slope = float((x * y).sum()) / sum_xx
    if not (np.isfinite(slope) and slope > 0.0):
        return None
    return slope


def _score(btc: pd.Series, coin: pd.Series, h: float) -> float | None:
    """z-score of today's gap against the 60 days before today."""
    gap = (h * np.log(btc) - np.log(coin)) / (1.0 + h)
    today = float(gap.iloc[-1])
    past = gap.iloc[-(SCORE_WINDOW + 1):-1].dropna()
    if not np.isfinite(today) or len(past) < MIN_SCORE_VALUES:
        return None
    std = float(past.std(ddof=1))
    if not std > 0.0:
        return None
    return (today - float(past.mean())) / std


def _is_dead(coin: pd.Series) -> bool:
    """No price today, or the same close for the last STALE_DAYS days."""
    last = coin.iloc[-1]
    if pd.isna(last):
        return True
    recent = coin.iloc[-STALE_DAYS:]
    return len(recent) == STALE_DAYS and bool((recent == last).all())


class Strategy(BaseStrategy):
    universe = [BITCOIN, *COINS]
    rebalance = "D"
    lookback = 700

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        closes = prices.where(prices > 0.0)
        btc = closes[BITCOIN]
        today = (ctx.date.month, ctx.date.day)

        open_pairs: dict[str, tuple[float, float]] = {}  # coin -> (side, h)
        changed = False
        for name in COINS:
            coin = closes[name]
            held = ctx.holdings.get(name, 0.0)
            dead = _is_dead(coin)

            if held != 0.0:
                # side: +1 = long coin, short BTC; -1 = long BTC, short coin.
                side = 1.0 if held > 0.0 else -1.0
                signal_year = (ctx.entry_date[name] - pd.Timedelta(days=1)).year
                expired = signal_year < ctx.date.year and today >= EXPIRY_MONTH_DAY
                h = None if dead or expired else _hedge_slope(btc, coin, signal_year)
                if h is None:
                    changed = True
                    continue
                z = _score(btc, coin, h)
                if z is not None and side * z <= 0.0:
                    changed = True
                    continue
                open_pairs[name] = (side, h)
            elif not dead:
                h = _hedge_slope(btc, coin, ctx.date.year)
                if h is None:
                    continue
                z = _score(btc, coin, h)
                if z is not None and abs(z) > ENTRY_Z:
                    open_pairs[name] = (1.0 if z > 0.0 else -1.0, h)
                    changed = True

        if not changed:
            return None

        target = {ticker: 0.0 for ticker in self.universe}
        for name, (side, h) in open_pairs.items():
            target[name] = side * SLICE / (1.0 + h)
            target[BITCOIN] -= side * SLICE * h / (1.0 + h)
        return target
