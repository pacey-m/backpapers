"""Composite FX style portfolio (carry, momentum, value).

Paper: Kroencke, T. A., Schindler, F. and Schrimpf, A. (2013), "International
Diversification Benefits with Foreign Exchange Investment Styles", Review of
Finance (listed in meta as European Finance Review). doi:10.1093/rof/rft047

Rules (meta.json "rules"):
1. Foreign currencies are EUR, GBP, AUD, NZD, JPY, CHF, CAD, NOK and SEK, each
   traded against USD through its pair. Long a foreign currency means long
   EUR_USD, GBP_USD, AUD_USD or NZD_USD, or short USD_JPY, USD_CHF, USD_CAD,
   USD_NOK or USD_SEK. Short a foreign currency is the reverse.
2. On the last weekday-session of each month, compute three scores per
   foreign currency.
3. Carry score: the foreign currency's interest rate minus the USD rate, read
   from each pair's interest-rate difference. For pairs quoted as USD_XXX,
   flip the sign of the difference so the score is XXX minus USD.
4. Momentum score: the foreign currency's return against USD over the past
   252 weekdays, using pair prices and inverting USD_XXX pairs.
5. Value score: minus the foreign currency's return against USD over the past
   500 weekdays. This is a proxy for long-run mean reversion toward fair value.
6. For each style, rank the nine currencies by score. Go long the top three at
   +1/3 each and short the bottom three at -1/3 each, so each style is
   dollar-neutral with gross 2.
7. Final weight per pair is the equal average (1/3 each) of the three style
   weights, converted to pair positions with the sign rules above. Gross
   exposure is at most 2.
8. No other positions are held. Positions are held until the next month-end
   rebalance.

Implementation notes
* The return over N weekdays is the close at t over the close N sessions
  earlier (N + 1 rows). A USD_XXX pair's price is XXX per USD, so XXX's return
  against USD is old / new - 1.
* If the window has fewer than 501 rows, a carry rate is missing from
  ctx.carry, or any score is NaN/inf, the strategy holds nothing that month
  (simplest reading of "skip months with insufficient data").
* Ties in a ranking are broken by the fixed currency order listed in rule 1.
* The engine's one forced initial decision (not a month-end) uses the same rule.
* Only three rows of prices are read (converted once to numpy), so each call
  is cheap.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

# Pairs in the fixed currency order EUR, GBP, AUD, NZD, JPY, CHF, CAD, NOK, SEK.
PAIRS: list[str] = [
    "EUR_USD", "GBP_USD", "AUD_USD", "NZD_USD",
    "USD_JPY", "USD_CHF", "USD_CAD", "USD_NOK", "USD_SEK",
]
# True if the foreign currency is the pair's base (XXX_USD).
IS_BASE: list[bool] = [True, True, True, True, False, False, False, False, False]
MOM_DAYS = 252
VALUE_DAYS = 500
N_SIDE = 3
LEG_WEIGHT = 1.0 / 3.0
STYLE_WEIGHT = 1.0 / 3.0


def _style_weights(scores: list[float]) -> list[float]:
    """+1/3 on the top three scores, -1/3 on the bottom three (ties by order)."""
    order = sorted(range(len(scores)), key=lambda i: (-scores[i], i))
    w = [0.0] * len(scores)
    for i in order[:N_SIDE]:
        w[i] = LEG_WEIGHT
    for i in order[-N_SIDE:]:
        w[i] = -LEG_WEIGHT
    return w


def _fx_return(new: float, old: float, is_base: bool) -> float:
    if not (new > 0.0 and old > 0.0):
        return float("nan")
    return new / old - 1.0 if is_base else old / new - 1.0


class Strategy(BaseStrategy):
    universe = [
        "EUR_USD", "GBP_USD", "AUD_USD", "NZD_USD",
        "USD_JPY", "USD_CHF", "USD_CAD", "USD_NOK", "USD_SEK",
    ]
    rebalance = "M"
    lookback = 520

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        if len(prices) < VALUE_DAYS + 1:
            return {}

        rows = prices[PAIRS].iloc[[-1 - VALUE_DAYS, -1 - MOM_DAYS, -1]].to_numpy(dtype=float)
        old_val, old_mom, new = rows[0], rows[1], rows[2]

        carry: list[float] = []
        mom: list[float] = []
        value: list[float] = []
        for i, pair in enumerate(PAIRS):
            diff = ctx.carry.get(pair)
            if diff is None:
                return {}
            is_base = IS_BASE[i]
            carry.append(float(diff) if is_base else -float(diff))
            mom.append(_fx_return(float(new[i]), float(old_mom[i]), is_base))
            value.append(-_fx_return(float(new[i]), float(old_val[i]), is_base))

        if not all(math.isfinite(x) for x in carry + mom + value):
            return {}

        styles = [_style_weights(carry), _style_weights(mom), _style_weights(value)]
        out: dict[str, float] = {}
        for i, pair in enumerate(PAIRS):
            ccy_w = STYLE_WEIGHT * (styles[0][i] + styles[1][i] + styles[2][i])
            out[pair] = float(ccy_w if IS_BASE[i] else -ccy_w)
        return out
