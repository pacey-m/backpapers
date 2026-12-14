"""NY Open opening-range bias + inversion FVG retest (QQQ, 15-minute bars).

Paper: Syed, A. R. (2026), "NY Open iFVG -> POC Magnet v2: Opening-Range Bias,
Displacement-Inverted Fair Value Gaps and Session Volume-Profile Targets -
Signal Rules, Mathematics and Trade-by-Trade Validation on NAS100", Zenodo
working paper. doi:10.5281/zenodo.25107816

Rules (meta.json "rules"):
1. Use 15-minute bars of QQQ (regular hours, New York time). Decisions are made
   at each bar's close (decision times 09:45, 10:00, ..., 15:45 and 'close-1');
   orders fill one minute later. The ATR is Wilder's 14-bar ATR on 15-minute
   bars: ATR_t = (13*ATR_{t-1} + TR_t)/14, with TR = max(H-L, |H-prevC|,
   |L-prevC|). It runs continuously across days.
2. Opening range: the 09:30 bar (09:30-09:45) high ORH and low ORL. From the
   close of the 09:30 bar, the OR state s starts at 0 each day. It is set to +1
   when a bar closes above ORH and to -1 when a bar closes below ORL, otherwise
   it keeps the previous value.
3. Swing pivots with k=5: bar c=t-5 is a pivot high if H_c >= H_{c-j} and
   H_c > H_{c+j} for j=1..5. It is a pivot low if L_c <= L_{c-j} and
   L_c < L_{c+j} for j=1..5. Pivots are tracked across days. Let SH1 and SL1 be
   the latest swing high and low. Structure trend tau becomes +1 when a close
   exceeds an untaken SH1 (that level is then taken), and -1 when a close falls
   below an untaken SL1. tau carries across days (initially 0).
4. Long bias = tau=+1 and s=+1. Short bias = tau=-1 and s=-1.
5. Fair value gaps: a bullish FVG forms at bar t when L_t > H_{t-2} and
   L_t - H_{t-2} >= 0.15*ATR_t, with zone [H_{t-2}, L_t]. A bearish FVG forms
   when H_t < L_{t-2} and L_{t-2} - H_t >= 0.15*ATR_t, with zone [H_t, L_{t-2}].
   FVGs expire after 150 bars. Track at most the 60 most recent.
6. Inversion: a bullish FVG becomes a short iFVG when a later bar closes below
   the zone bottom and that bar's body is bearish with |C-O| >= 0.5*ATR. A
   bearish FVG becomes a long iFVG when a later bar closes above the zone top
   with a bullish body >= 0.5*ATR. An FVG closed through by a bar without the
   displacement body is not inverted and stays an ordinary FVG. An iFVG is
   deleted if a later close goes back through it (below the bottom of a long
   iFVG [b,u], above the top of a short one).
7. Entry window: decision bars closing from 09:45 up to and including the 11:45
   bar close. A long iFVG [b,u] is retested if Low <= u and Close > u. A short
   iFVG [b,u] is retested if High >= b and Close < b. The retest must occur on
   a bar after the inversion bar. If several qualify, use the most recent.
   Enter long if long bias and a long retest coincide, otherwise short if short
   bias and a short retest coincide. Each iFVG can be traded once. Maximum 2
   trades per day. Wait at least 3 bars after any exit. Only one position at a
   time.
8. Stop and risk: long Stop = min(b, retest-bar Low) - 0.1*ATR; short Stop =
   max(top of iFVG, retest-bar High) + 0.1*ATR. R = |entry close - Stop|. If
   R < 0.35*ATR, widen the stop so that R = 0.35*ATR.
9. Targets: TP1 = entry +/- 2R, TP2 = entry +/- 4R.
10. Management, at each bar close after entry: first the stop (a close beyond
    the stop exits everything), then TP1. At TP1 close half and move the stop
    to the entry price. The remainder exits at TP2, beyond the break-even stop,
    or at 'close-1'. Always flat at the end of each day.
11. Position size: weight = 0.01 / (R / entry price), capped at 1.0 of NAV;
    positive long, negative short; half removed at TP1.

Implementation notes
* The engine passes no state, so every call replays the rules bar by bar over
  the whole window (LOOKBACK = 400 bars, about 15 sessions): ATR (seeded with
  the first bar's TR), pivots, tau, FVGs/iFVGs (including "traded once"), and
  the simulated trades of every day. tau and pivots therefore start at 0/none at
  the window start (an approximation of "carries across days"; 400 bars far
  exceed the 150-bar FVG life and the ATR warm-up).
* An order is sent only when the replay shows an event on the current bar:
  entry -> the full weight, TP1 -> half the entry weight, exit -> 0. Otherwise
  None. Entries are sent only when ctx.holdings is flat; TP1/exit only when a
  position is held. The 'close-1' decision (minute not on a 15-minute boundary)
  flattens any position.
* Stops and targets are close-based: "beyond the stop" is a strict close past
  it; a target is "reached" when the close is at or past it. If one close
  reaches both TP1 and TP2, TP1 is taken and then the remainder exits.
* The bar ending at the session close is never a decision bar (the position is
  already flat at 'close-1'); it still updates ATR, pivots, tau and FVGs.
* The OR bar itself cannot change s. A day whose 09:30 bar is not in the window
  is not traded. "Wait 3 bars after an exit" means entry bar index - exit bar
  index >= 3; the cooldown and the trade count reset each day.
* Quick exit: when flat and outside the entry window the replay is skipped
  (no event can occur), which gives the same result faster.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

TICKER = "QQQ"
LOOKBACK = 400
ATR_N = 14
PIVOT_K = 5
FVG_MIN_ATR = 0.15
FVG_EXPIRY = 150
FVG_MAX = 60
DISPLACEMENT_ATR = 0.5
STOP_BUFFER_ATR = 0.1
MIN_R_ATR = 0.35
TP1_R = 2.0
TP2_R = 4.0
MAX_TRADES_PER_DAY = 2
COOLDOWN_BARS = 3
RISK = 0.01
MAX_WEIGHT = 1.0
OR_END_MIN = 9 * 60 + 45      # 09:45, the close of the 09:30 bar
ENTRY_LAST_MIN = 11 * 60 + 45  # 11:45, last entry bar close


def _simulate(o, h, l, c, minute, day, last_of_day):
    """Replay the rules; return (event on the last bar, entry weight)."""
    n = len(c)
    atr = 0.0
    sh = sl = None
    sh_taken = sl_taken = True
    tau = 0
    zones: list[dict] = []
    s = 0
    orh = orl = 0.0
    or_valid = False
    trades = 0
    last_exit = None
    pos = 0
    w = entry = stop = tp1 = tp2 = 0.0
    tp1_hit = False
    entry_i = -1
    event = None

    for i in range(n):
        event = None
        new_day = i == 0 or day[i] != day[i - 1]
        if new_day:
            s, trades, last_exit = 0, 0, None
            orh, orl = h[i], l[i]
            or_valid = minute[i] == OR_END_MIN

        # ATR (Wilder)
        if i == 0:
            atr = h[i] - l[i]
        else:
            tr = max(h[i] - l[i], abs(h[i] - c[i - 1]), abs(l[i] - c[i - 1]))
            atr = ((ATR_N - 1) * atr + tr) / ATR_N

        # Pivots confirmed at i for bar i-5
        if i >= 2 * PIVOT_K:
            p = i - PIVOT_K
            if all(h[p] >= h[p - j] and h[p] > h[p + j] for j in range(1, PIVOT_K + 1)):
                sh, sh_taken = h[p], False
            if all(l[p] <= l[p - j] and l[p] < l[p + j] for j in range(1, PIVOT_K + 1)):
                sl, sl_taken = l[p], False

        # Structure trend
        if sh is not None and not sh_taken and c[i] > sh:
            tau, sh_taken = 1, True
        if sl is not None and not sl_taken and c[i] < sl:
            tau, sl_taken = -1, True

        # Opening-range state
        if not new_day:
            if c[i] > orh:
                s = 1
            elif c[i] < orl:
                s = -1

        # Expire, invert, delete zones
        zones = [z for z in zones if i - z["born"] <= FVG_EXPIRY]
        body = c[i] - o[i]
        kept = []
        for z in zones:
            if z["kind"] == "bull" and c[i] < z["lo"] and -body >= DISPLACEMENT_ATR * atr:
                z["kind"], z["inv"] = "short", i
            elif z["kind"] == "bear" and c[i] > z["hi"] and body >= DISPLACEMENT_ATR * atr:
                z["kind"], z["inv"] = "long", i
            elif z["kind"] == "long" and c[i] < z["lo"]:
                continue
            elif z["kind"] == "short" and c[i] > z["hi"]:
                continue
            kept.append(z)
        zones = kept

        # Trading
        if last_of_day[i]:
            if pos != 0:
                pos, last_exit = 0, i
        elif pos != 0 and i > entry_i:
            if (pos > 0 and c[i] < stop) or (pos < 0 and c[i] > stop):
                pos, last_exit, event = 0, i, "exit"
            else:
                if not tp1_hit and ((pos > 0 and c[i] >= tp1) or (pos < 0 and c[i] <= tp1)):
                    tp1_hit, stop, event = True, entry, "tp1"
                if tp1_hit and ((pos > 0 and c[i] >= tp2) or (pos < 0 and c[i] <= tp2)):
                    pos, last_exit, event = 0, i, "exit"
        elif (pos == 0 and or_valid and OR_END_MIN <= minute[i] <= ENTRY_LAST_MIN
              and trades < MAX_TRADES_PER_DAY
              and (last_exit is None or i - last_exit >= COOLDOWN_BARS)
              and tau != 0 and tau == s):
            want = "long" if tau == 1 else "short"
            cands = [
                z for z in zones
                if z["kind"] == want and not z["traded"] and z["inv"] < i
                and ((want == "long" and l[i] <= z["hi"] and c[i] > z["hi"])
                     or (want == "short" and h[i] >= z["lo"] and c[i] < z["lo"]))
            ]
            if cands:
                z = max(cands, key=lambda q: (q["inv"], q["born"]))
                if want == "long":
                    st = min(z["lo"], l[i]) - STOP_BUFFER_ATR * atr
                    r = c[i] - st
                    if r < MIN_R_ATR * atr:
                        r = MIN_R_ATR * atr
                else:
                    st = max(z["hi"], h[i]) + STOP_BUFFER_ATR * atr
                    r = st - c[i]
                    if r < MIN_R_ATR * atr:
                        r = MIN_R_ATR * atr
                if r > 0.0 and c[i] > 0.0:
                    sign = 1 if want == "long" else -1
                    z["traded"] = True
                    pos, entry, entry_i, tp1_hit = sign, c[i], i, False
                    stop = entry - sign * r
                    tp1 = entry + sign * TP1_R * r
                    tp2 = entry + sign * TP2_R * r
                    w = sign * min(RISK * entry / r, MAX_WEIGHT)
                    trades += 1
                    event = "enter"

        # New FVG at i
        if i >= 2:
            if l[i] > h[i - 2] and l[i] - h[i - 2] >= FVG_MIN_ATR * atr:
                zones.append({"lo": h[i - 2], "hi": l[i], "kind": "bull",
                              "born": i, "inv": -1, "traded": False})
            elif h[i] < l[i - 2] and l[i - 2] - h[i] >= FVG_MIN_ATR * atr:
                zones.append({"lo": h[i], "hi": l[i - 2], "kind": "bear",
                              "born": i, "inv": -1, "traded": False})
            if len(zones) > FVG_MAX:
                zones = zones[-FVG_MAX:]

    return event, w


class Strategy(BaseStrategy):
    universe = ["QQQ"]
    rebalance = "I"
    decision_times = [
        f"{m // 60:02d}:{m % 60:02d}" for m in range(OR_END_MIN, 15 * 60 + 46, 15)
    ] + ["close-1"]
    bar = "15Min"
    fields = ["open", "high", "low", "close"]
    lookback = LOOKBACK

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float | None] | None:
        held = float(ctx.holdings.get(TICKER, 0.0))
        now = ctx.time
        if now is not None and now.minute % 15 != 0:  # 'close-1': flat overnight
            return {TICKER: 0.0} if held != 0.0 else None

        frame = pd.DataFrame({
            "o": prices["open"][TICKER], "h": prices["high"][TICKER],
            "l": prices["low"][TICKER], "c": prices["close"][TICKER],
        }).dropna()
        if len(frame) < 3:
            return None
        idx = frame.index
        minute = np.asarray(idx.hour * 60 + idx.minute)
        if held == 0.0 and not (OR_END_MIN <= minute[-1] <= ENTRY_LAST_MIN):
            return None

        day = np.asarray(idx.normalize().asi8)
        last_of_day = np.zeros(len(frame), dtype=bool)
        last_of_day[:-1] = day[1:] != day[:-1]
        event, w = _simulate(
            frame["o"].to_numpy(dtype=float), frame["h"].to_numpy(dtype=float),
            frame["l"].to_numpy(dtype=float), frame["c"].to_numpy(dtype=float),
            minute, day, last_of_day,
        )

        if event == "enter" and held == 0.0:
            return {TICKER: float(w)}
        if event == "tp1" and held != 0.0 and np.sign(held) == np.sign(w):
            return {TICKER: float(w / 2.0)}
        if event == "exit" and held != 0.0:
            return {TICKER: 0.0}
        return None
