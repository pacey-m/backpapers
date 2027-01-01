"""Bollinger lower-band rebound longs on 15-minute crypto bars in six UTC hours.

Paper: Liu, J. and DeepSeek Harness (2026), "A Bollinger-Band Mean-Reversion Long
Strategy on 15-Minute OKX Perpetual Futures: Signal Construction, Quality Tiers,
and Out-of-Sample Decay", Zenodo. doi:10.5281/zenodo.24807120

Rules (meta.json "rules"):
1. Each coin is handled separately on 15-minute candles (open, high, low, close,
   volume) in UTC. Decide at every quarter-hour close, all day. A new entry is
   allowed only when the just-closed candle t opens in UTC hour 1, 7, 8, 19, 21
   or 23 (our choice: the hour is that of the candle's opening time), that is,
   closes at 01:15-02:00, 07:15-09:00, 19:15-20:00, 21:15-22:00 or 23:15-24:00.
2. Price pattern. Bollinger lower band LB = mean of the last 40 closes minus 2
   population standard deviations of those 40 closes. Require all of: the
   previous candle's close is below the previous candle's LB; the previous candle
   is bearish (close below open); candle t closes above the previous close.
3. RSI(14) of closes at candle t, with Wilder smoothing (our choice: seeded with
   a simple average), must be at least 37.9.
4. The 24-hour return, close(t) / close(t-96) - 1, must be -2.60% or lower.
5. KDJ(5,3,3): RSV = 100 x (close - lowest low of the last 5 candles) /
   (highest high of the last 5 - that lowest low); K = 2/3 previous K + 1/3 RSV;
   D = 2/3 previous D + 1/3 K (our choice: K and D start at 50, and RSV is 50 if
   the 5-candle range is zero). Require K > D at candle t.
6. ATR(14) with Wilder smoothing of the true range (our choice: seeded with a
   simple average). ATR(t) / close(t) must lie between 0.3% and 2.0%, both
   included.
7. Stop distance d = 0.8 x ATR(t), limited to no less than 0.4% and no more than
   1.5% of close(t). The stop fraction is s = d / close(t). Take the signal only
   if s is at least 0.5%.
8. Quality score. Volume ratio VR = volume(t) / mean volume of the last 20
   candles including t. Depth = max(0, (LB(t) - close(t)) / close(t) x 100),
   using candle t's band. Score = depth x 100 + min(VR, 3) x 10.
9. Tier by score (lower bound included, upper excluded): Q1 below 7.5 (VR below
   0.75); Q2 7.5 to 10 (VR 0.75 to 1.0); Q3 10 to 13.7 (VR 1.0 to 1.37); Q4 13.7
   to 18.7 (VR 1.37 to 1.87); Q5 18.7 or more. Q5 is skipped. A signal is also
   skipped if VR is not inside the volume range of the tier its score picks.
10. Position size, long only. Each tier has a position multiple m, a risk cap r
    and a leverage cap L: Q1 0.6, 5%, 20; Q2 1.0, 9%, 35; Q3 1.0, 9%, 35; Q4 2.0,
    12%, 50. The paper's notional as a multiple of equity is N = m x min(r / s,
    L). The coin's target weight is N / 48 (our choice of scale: 48 is the
    largest possible N, a Q4 trade with s = 0.5%). So one coin is at most 100%
    of NAV and both together at most 200%, and tighter stops get proportionally
    larger positions. Capital not in a position stays in cash.
11. Price exits. The stop is close(t) - d and the target is close(t) + R x d,
    both fixed from the signal candle, with R = 3.0 for Q1, 2.0 for Q2, 2.5 for
    Q3 and 2.0 for Q4. At each later quarter-hour close, sell the whole position
    if that candle's low is at or below the stop, or its high is at or above the
    target.
    Time exit: if neither level has been reached, sell at the decision at the
    close of the 60th candle after the signal candle (15 hours).
12. Each coin has at most one open position: signals arriving while it is held,
    including at the decision that closes it, are ignored (our choice). The
    position's weight is not adjusted between entry and exit. The paper's sample
    had only a few trades per coin per year, so the strategy is expected to be in
    cash nearly all the time.

Implementation notes
* Indicators use each coin's available candles (gaps are skipped, not filled).
  The window is 500 candles, so the recursive RSI, ATR and KDJ have converged.
  No entry is taken with fewer than 200 candles (97 plus warm-up).
* An entry needs the latest candle to be the one that has just closed.
* The signal candle of a held position is the one ending at the quarter hour at
  or just before the entry fill. Its stop, target and tier are recomputed from
  history, not anchored on the fill price.
* The 60-candle time exit is counted as 15 hours of clock time.
* Stops and targets are detected on completed candles and sold at market.
* Returns None when neither coin enters or exits; an unchanged coin gets None.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

COINS = ["BTC-USD", "ETH-USD"]
FIELDS = ["open", "high", "low", "close", "volume"]
CANDLE = pd.Timedelta(minutes=15)
MAX_HOLD = 60 * CANDLE
ENTRY_HOURS = (1, 7, 8, 19, 21, 23)
MIN_CANDLES = 200

BB_N = 40
BB_K = 2.0
RSI_N = 14
RSI_MIN = 37.9
DAY_CANDLES = 96
DAY_RETURN_MAX = -0.026
KDJ_N = 5
KDJ_ALPHA = 1.0 / 3.0
ATR_N = 14
ATR_MIN = 0.003
ATR_MAX = 0.020
STOP_ATR = 0.8
STOP_MIN = 0.004
STOP_MAX = 0.015
MIN_STOP_FRACTION = 0.005
VOL_N = 20
VR_CAP = 3.0
SCALE = 48.0

# (score upper bound, VR low, VR high, m, r, L, R) for Q1 to Q4; above is Q5.
TIERS = (
    (7.5, 0.0, 0.75, 0.6, 0.05, 20.0, 3.0),
    (10.0, 0.75, 1.0, 1.0, 0.09, 35.0, 2.0),
    (13.7, 1.0, 1.37, 1.0, 0.09, 35.0, 2.5),
    (18.7, 1.37, 1.87, 2.0, 0.12, 50.0, 2.0),
)


def _lower_band(close: np.ndarray) -> float:
    window = close[-BB_N:]
    return float(window.mean() - BB_K * window.std(ddof=0))


def _wilder(values: np.ndarray, n: int) -> float:
    """Latest Wilder average, seeded with the simple average of the first n."""
    seeded = np.concatenate(([values[:n].mean()], values[n:]))
    return float(pd.Series(seeded).ewm(alpha=1.0 / n, adjust=False).mean().iloc[-1])


def _atr(candles: pd.DataFrame) -> float:
    high = candles["high"].to_numpy(dtype=float)[1:]
    low = candles["low"].to_numpy(dtype=float)[1:]
    previous = candles["close"].to_numpy(dtype=float)[:-1]
    true_range = np.maximum(high - low, np.maximum(np.abs(high - previous), np.abs(low - previous)))
    return _wilder(true_range, ATR_N)


def _stop_distance(atr: float, close: float) -> float:
    return min(max(STOP_ATR * atr, STOP_MIN * close), STOP_MAX * close)


def _rsi(close: np.ndarray) -> float:
    change = np.diff(close)
    gain = _wilder(np.maximum(change, 0.0), RSI_N)
    loss = _wilder(np.maximum(-change, 0.0), RSI_N)
    if gain + loss <= 0.0:
        return float("nan")
    return 100.0 * gain / (gain + loss)


def _k_above_d(candles: pd.DataFrame) -> bool:
    lowest = candles["low"].rolling(KDJ_N).min()
    highest = candles["high"].rolling(KDJ_N).max()
    span = highest - lowest
    rsv = (100.0 * (candles["close"] - lowest) / span).where(span > 0.0, 50.0)
    seeded = np.concatenate(([50.0], rsv.to_numpy(dtype=float)[KDJ_N - 1:]))
    k = pd.Series(seeded).ewm(alpha=KDJ_ALPHA, adjust=False).mean()
    d = k.ewm(alpha=KDJ_ALPHA, adjust=False).mean()
    return bool(k.iloc[-1] > d.iloc[-1])


def _tier(candles: pd.DataFrame) -> tuple[float, ...] | None:
    """Tier of the last candle, or None if it is skipped."""
    close = candles["close"].to_numpy(dtype=float)
    volume = candles["volume"].to_numpy(dtype=float)
    mean_volume = float(volume[-VOL_N:].mean())
    if mean_volume <= 0.0:
        return None
    vr = float(volume[-1]) / mean_volume
    depth = max(0.0, (_lower_band(close) - close[-1]) / close[-1] * 100.0)
    score = depth * 100.0 + min(vr, VR_CAP) * 10.0
    for tier in TIERS:
        if score < tier[0]:
            return tier if tier[1] <= vr < tier[2] else None
    return None


def _entry_weight(candles: pd.DataFrame) -> float | None:
    """Target weight if the last candle is a signal, else None."""
    close = candles["close"].to_numpy(dtype=float)
    last = float(close[-1])

    if last / close[-1 - DAY_CANDLES] - 1.0 > DAY_RETURN_MAX:
        return None
    previous_open = float(candles["open"].iloc[-2])
    previous_close = float(close[-2])
    if not (previous_close < _lower_band(close[:-1])
            and previous_close < previous_open
            and last > previous_close):
        return None

    tier = _tier(candles)
    if tier is None:
        return None

    atr = _atr(candles)
    if not ATR_MIN <= atr / last <= ATR_MAX:
        return None
    stop_fraction = _stop_distance(atr, last) / last
    if stop_fraction < MIN_STOP_FRACTION:
        return None
    if not _rsi(close) >= RSI_MIN:
        return None
    if not _k_above_d(candles):
        return None

    _, _, _, multiple, risk_cap, leverage_cap, _ = tier
    return float(multiple * min(risk_cap / stop_fraction, leverage_cap) / SCALE)


def _should_exit(candles: pd.DataFrame, entered: pd.Timestamp, now: pd.Timestamp) -> bool:
    signal_end = entered.floor("15min")
    if now - signal_end >= MAX_HOLD:
        return True

    # Number of candles up to and including the signal candle.
    count = int(candles.index.searchsorted(signal_end, side="right"))
    if count < BB_N or count >= len(candles):
        return False  # levels unavailable, or no candle after the signal yet
    history = candles.iloc[:count]
    tier = _tier(history)
    if tier is None:
        return False
    close = float(history["close"].iloc[-1])
    distance = _stop_distance(_atr(history), close)
    stop = close - distance
    target = close + tier[6] * distance
    return bool(candles["low"].iloc[-1] <= stop or candles["high"].iloc[-1] >= target)


class Strategy(BaseStrategy):
    universe = ["BTC-USD", "ETH-USD"]
    rebalance = "I"
    decision_times = [
        f"{hour:02d}:{minute:02d}"
        for hour in range(24)
        for minute in (0, 15, 30, 45)
        if hour or minute
    ] + ["close"]
    bar = "15Min"
    fields = ["open", "high", "low", "close", "volume"]
    lookback = 500

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float | None] | None:
        now = ctx.time
        entry_time = (now - CANDLE).hour in ENTRY_HOURS
        if not entry_time and not ctx.holdings:
            return None

        target: dict[str, float | None] = {coin: None for coin in COINS}
        for coin in COINS:
            held = coin in ctx.holdings
            if not held and not entry_time:
                continue
            candles = pd.DataFrame({name: prices[name][coin] for name in FIELDS}).dropna()

            if held:
                if _should_exit(candles, ctx.entry_date[coin], now):
                    target[coin] = 0.0
                continue

            if len(candles) < MIN_CANDLES:
                continue
            end = candles.index[-1]
            if now - end >= CANDLE or (end - CANDLE).hour not in ENTRY_HOURS:
                continue
            target[coin] = _entry_weight(candles)

        if all(weight is None for weight in target.values()):
            return None
        return target
