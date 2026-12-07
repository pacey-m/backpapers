"""VIX regime switch between sector trend and RSI mean reversion.

Paper: Kim, M. (2026), "Behavioral Economics in the Stock Market: The Deviation
From Expected Utility Theory", SSRN working paper. doi:10.2139/ssrn.7728861

Rules (meta.json "rules"):
1. Universe: XLB, XLE, XLF, XLI, XLK, XLP, XLU, XLV, XLY. Each ETF has a slice
   of 1/9 of NAV. ^VIX is a signal only, with weight 0.
2. Decide on every session's close. Trades execute at the next session's close.
3. Regime: if the ^VIX close on the decision date is below 20, the regime is
   CALM; if it is 20 or above, the regime is STRESS.
4. CALM regime (trend rule): for each ETF, compute the 50-session and
   200-session simple moving averages of daily adjusted closes. If the 50-day
   average is above the 200-day average, hold the ETF at weight 1/9;
   otherwise weight 0.
5. STRESS regime (RSI mean-reversion rule): for each ETF, compute the
   14-session RSI with Wilder smoothing on daily adjusted closes.
6. In the STRESS regime, an ETF not currently held is bought at weight 1/9
   when its RSI(14) falls below 30.
7. In the STRESS regime, an ETF currently held is sold to 0 when its RSI(14)
   rises above 50. Otherwise it stays held.
8. Regime change from CALM to STRESS: ETFs held under the trend rule are kept
   only if their RSI(14) is at or below 50; all others go to 0. From then on,
   the RSI entry and exit rules apply.
9. Regime change from STRESS to CALM: all weights are reset immediately to the
   trend-rule weights.
10. The strategy is long-only, with no leverage. Unallocated slices stay in
    cash, which earns nothing.

Implementation notes
* "Held" means a positive weight in ctx.holdings (the positions at the close
  of the decision date); no state is kept between calls.
* The previous regime is read from the previous session's ^VIX close in the
  window, so a regime change is detected without bookkeeping. A missing ^VIX
  close is replaced by the last available one.
* Rule 8's treatment of held ETFs (keep if RSI <= 50, else sell) is the same as
  the STRESS exit rule, so on the CALM-to-STRESS day the STRESS rules are
  applied as a whole. Reading "all others go to 0" as referring to held ETFs,
  a not-held ETF with RSI < 30 may also be bought that day (simplest reading;
  it also covers the first decision with no positions).
* Positions that simply stay held are returned as None (kept, not traded), so
  drifting slices are not re-trimmed every day. New entries are bought at 1/9.
  On the STRESS-to-CALM day (rule 9) every trend-on ETF is set to exactly 1/9.
* RSI: Wilder smoothing (exponential, alpha = 1/14) of gains and losses of
  daily close-to-close changes, seeded over the whole window (lookback 700) so
  the values are stable. If the average loss is 0, RSI = 100.
* An ETF with fewer than 200 valid closes in the window gets weight 0.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

ETFS = ["XLB", "XLE", "XLF", "XLI", "XLK", "XLP", "XLU", "XLV", "XLY"]
VIX = "^VIX"
SLICE = 1.0 / 9.0
VIX_THRESHOLD = 20.0
SMA_FAST = 50
SMA_SLOW = 200
RSI_LEN = 14
RSI_ENTRY = 30.0
RSI_EXIT = 50.0


def wilder_rsi(close: pd.Series) -> float:
    """RSI(14) with Wilder smoothing on the latest close; NaN if not computable."""
    delta = close.diff().dropna()
    if len(delta) < RSI_LEN:
        return float("nan")
    gain = delta.clip(lower=0.0)
    loss = (-delta).clip(lower=0.0)
    avg_gain = float(gain.ewm(alpha=1.0 / RSI_LEN, adjust=False).mean().iloc[-1])
    avg_loss = float(loss.ewm(alpha=1.0 / RSI_LEN, adjust=False).mean().iloc[-1])
    if avg_loss <= 0.0:
        return 100.0
    return 100.0 - 100.0 / (1.0 + avg_gain / avg_loss)


class Strategy(BaseStrategy):
    universe = ETFS + [VIX]
    rebalance = "D"
    lookback = 700

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float | None]:
        vix = prices[VIX].ffill()
        vix_now = float(vix.iloc[-1])
        out: dict[str, float | None] = {VIX: 0.0}
        if vix_now != vix_now:  # no VIX close at all: stay flat
            out.update({t: 0.0 for t in ETFS})
            return out

        stress = vix_now >= VIX_THRESHOLD
        vix_prev = float(vix.iloc[-2]) if len(vix) >= 2 else vix_now
        prev_stress = stress if vix_prev != vix_prev else vix_prev >= VIX_THRESHOLD
        to_calm = prev_stress and not stress

        for t in ETFS:
            close = prices[t].dropna()
            held = ctx.holdings.get(t, 0.0) > 0.0
            if len(close) < SMA_SLOW:
                out[t] = 0.0
                continue
            if stress:
                rsi = wilder_rsi(close)
                if rsi != rsi:
                    out[t] = 0.0
                elif held:
                    out[t] = 0.0 if rsi > RSI_EXIT else None
                else:
                    out[t] = SLICE if rsi < RSI_ENTRY else 0.0
            else:
                fast = float(close.iloc[-SMA_FAST:].mean())
                slow = float(close.iloc[-SMA_SLOW:].mean())
                if fast > slow:
                    out[t] = None if (held and not to_calm) else SLICE
                else:
                    out[t] = 0.0
        return out
