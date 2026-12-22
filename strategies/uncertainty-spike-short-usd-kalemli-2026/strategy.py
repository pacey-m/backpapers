"""Short the dollar during uncertainty spikes.

Paper: Kalemli-Ozcan, S., Soylu, C. and Yildirim, M. A. (2026), "Global Trade,
Tariff Uncertainty, and the US Dollar", AEA Papers and Proceedings.
doi:10.1257/pandp.20261039

Rules (meta.json "rules"):
1. Each session close, compute ratio = VIX close / mean of the last 60 VIX
   closes (including today).
2. Entry: if flat and ratio > 1.25, set the UUP weight to -1.0 (short the dollar).
3. Exit: if short and ratio < 1.05, set the weight to 0 (flat). While short and
   ratio >= 1.05, keep the position (return no change).
4. The VIX weight is always 0. No other positions are held and cash earns nothing.
5. The rule is expected to be out of the market (flat) most of the time,
   roughly 80-90% of sessions.
6. Rebalance daily. Trades execute at the next session's close.

Implementation notes
* UUP and ^VIX are aligned on dates and rows where either is missing are
  dropped. No signal is computed (no change, so flat at the start) until 60
  such rows exist.
* The current position is read from ctx.holdings: a negative UUP weight is
  "short", anything else is "flat".
* ^VIX is a signal only; it is given weight 0 whenever a trade is sent.
* On days when neither entry nor exit fires, return None (no trade, no cost);
  the short position drifts with UUP's price.
* lookback = 80 sessions leaves room for the 60-close window after dropping
  any missing rows.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

TRADED = "UUP"
SIGNAL = "^VIX"
WINDOW = 60
ENTRY_RATIO = 1.25
EXIT_RATIO = 1.05
SHORT_WEIGHT = -1.0


class Strategy(BaseStrategy):
    universe = ["UUP", "^VIX"]
    rebalance = "D"
    lookback = 80

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        aligned = prices[[TRADED, SIGNAL]].dropna()
        if len(aligned) < WINDOW:
            return None
        vix = aligned[SIGNAL].iloc[-WINDOW:]
        mean = float(vix.mean())
        if not mean > 0.0:
            return None
        ratio = float(vix.iloc[-1]) / mean
        if ratio != ratio:  # NaN guard
            return None

        is_short = ctx.holdings.get(TRADED, 0.0) < 0.0
        if not is_short and ratio > ENTRY_RATIO:
            return {TRADED: SHORT_WEIGHT, SIGNAL: 0.0}
        if is_short and ratio < EXIT_RATIO:
            return {TRADED: 0.0, SIGNAL: 0.0}
        return None
