"""Crisis-resilient top-15 momentum with a trend-based Treasury/gold switch.

Paper: Smith, J. (2026), "A Crisis-resilient Momentum and Multi-asset Trend
Strategy", SSRN working paper. doi:10.2139/ssrn.7714398

Rules (meta.json "rules"):
1. Rebalance at the last session of each month using daily adjusted closes.
2. Eligible stocks: the current S&P 500 members that have at least 253 sessions
   of price history with no missing values over the last 253 sessions.
3. Momentum score of each eligible stock: the average of its 63-session,
   126-session and 252-session total returns (price today divided by the price
   63, 126 or 252 sessions ago, minus 1). The most recent month is not skipped.
4. Volatility of each eligible stock: the standard deviation of its last 63
   daily returns, annualised by multiplying by sqrt(252).
5. Volatility screen: drop the eligible stocks whose volatility is in the top
   10% of the eligible cross-section (above the 90th percentile).
6. Selection: among the remaining stocks, pick the 15 with the highest
   momentum score.
7. Raw stock weights: proportional to 1/volatility across the 15 selected
   stocks, normalised to sum to 1.
8. Cap: no stock may exceed 10% of the stock sleeve. Clip any weight above 10%
   to 10% and redistribute the excess pro rata to the uncapped stocks. Repeat
   until no weight exceeds 10%.
9. Trend count on SPY: count how many of SPY's 21-, 63-, 126- and 252-session
   returns are positive (0 to 4). The base equity fraction is count/4.
10. Volatility crash brake: compute SPY's annualised 21-session realised
    volatility (std of the last 21 daily returns times sqrt(252)). If it
    exceeds 30%, halve the equity fraction.
11. Safe-haven choice: compute the correlation of SPY's and TLT's daily returns
    over the last 126 sessions. If it is negative, the haven is TLT; otherwise
    (zero or positive) the haven is GLD.
12. Final weights: each selected stock gets equity fraction x its capped sleeve
    weight. The chosen haven gets 1 - equity fraction. The other haven and SPY
    get 0. Long-only, unlevered, fully invested.

Implementation notes
* Stocks are the columns of ``prices`` other than SPY, TLT and GLD. SPY is a
  signal only and always gets weight 0.
* Daily returns are simple returns; standard deviations use pandas' default
  sample std (ddof=1). The 90th percentile is pandas' linear-interpolated
  quantile; stocks strictly above it are dropped.
* Stocks with a zero or non-finite volatility or momentum are skipped (1/vol
  would be undefined).
* Momentum ties are broken by ticker (alphabetical) for determinism.
* If fewer than 15 stocks pass, all that pass are used; if fewer than 10, the
  10% cap is infeasible and the inverse-volatility weights are left uncapped.
  If no stock passes, the equity fraction sits in cash.
* If TLT's or GLD's latest price is missing, the other haven is used; a
  correlation that cannot be computed (NaN) falls to the "otherwise" branch
  (GLD). If neither haven has a price, the haven share sits in cash.
* The engine's forced first decision is not a month-end; the rules are applied
  to the latest close there as well.
* lookback = 260 sessions covers the 253 rows needed (252-session returns).
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

SIGNAL = "SPY"
TLT = "TLT"
GLD = "GLD"
NON_STOCKS = {SIGNAL, TLT, GLD}

HISTORY = 253
MOM_LOOKBACKS = (63, 126, 252)
VOL_WINDOW = 63
VOL_QUANTILE = 0.90
N_STOCKS = 15
CAP = 0.10
TREND_LOOKBACKS = (21, 63, 126, 252)
BRAKE_WINDOW = 21
BRAKE_VOL = 0.30
CORR_WINDOW = 126
ANN = math.sqrt(252.0)


def _cap_weights(w: pd.Series, cap: float) -> pd.Series:
    """Clip weights at ``cap`` and redistribute the excess pro rata, repeatedly."""
    w = w.copy()
    capped = pd.Series(False, index=w.index)
    for _ in range(len(w) + 1):
        over = (w > cap + 1e-12) & ~capped
        if not over.any():
            break
        capped = capped | over
        excess = float((w[capped] - cap).sum())
        w[capped] = cap
        free = ~capped
        free_sum = float(w[free].sum())
        if free_sum <= 0.0:
            break
        w[free] = w[free] + excess * w[free] / free_sum
    return w


class Strategy(BaseStrategy):
    universe = ["SP500", "SPY", "TLT", "GLD"]
    rebalance = "M"
    lookback = 260

    def _sleeve(self, prices: pd.DataFrame) -> pd.Series:
        stocks = [c for c in prices.columns if c not in NON_STOCKS]
        if len(prices) < HISTORY or not stocks:
            return pd.Series(dtype=float)
        window = prices[stocks].iloc[-HISTORY:]
        window = window.loc[:, window.notna().all()]
        if window.shape[1] == 0:
            return pd.Series(dtype=float)

        last = window.iloc[-1]
        mom = sum(last / window.iloc[-1 - n] - 1.0 for n in MOM_LOOKBACKS) / len(MOM_LOOKBACKS)
        vol = window.pct_change().iloc[-VOL_WINDOW:].std() * ANN

        df = pd.DataFrame({"mom": mom, "vol": vol})
        df = df[np.isfinite(df["mom"]) & np.isfinite(df["vol"]) & (df["vol"] > 0.0)]
        if df.empty:
            return pd.Series(dtype=float)

        threshold = float(df["vol"].quantile(VOL_QUANTILE))
        df = df[df["vol"] <= threshold]
        df = df.sort_index().sort_values("mom", ascending=False, kind="mergesort")
        picked = df.iloc[:N_STOCKS]

        inv = 1.0 / picked["vol"]
        w = inv / float(inv.sum())
        if len(w) * CAP >= 1.0 - 1e-12:
            w = _cap_weights(w, CAP)
        return w

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        spy = prices[SIGNAL]
        last = float(spy.iloc[-1])

        count = sum(1 for n in TREND_LOOKBACKS if last / float(spy.iloc[-1 - n]) - 1.0 > 0.0)
        equity = count / len(TREND_LOOKBACKS)

        spy_ret = spy.pct_change()
        brake_vol = float(spy_ret.iloc[-BRAKE_WINDOW:].std()) * ANN
        if math.isfinite(brake_vol) and brake_vol > BRAKE_VOL:
            equity *= 0.5

        tlt_ok = TLT in prices.columns and bool(np.isfinite(prices[TLT].iloc[-1]))
        gld_ok = GLD in prices.columns and bool(np.isfinite(prices[GLD].iloc[-1]))
        haven = None
        if tlt_ok and gld_ok:
            tlt_ret = prices[TLT].pct_change()
            corr = float(spy_ret.iloc[-CORR_WINDOW:].corr(tlt_ret.iloc[-CORR_WINDOW:]))
            haven = TLT if (math.isfinite(corr) and corr < 0.0) else GLD
        elif tlt_ok:
            haven = TLT
        elif gld_ok:
            haven = GLD

        out: dict[str, float] = {}
        sleeve = self._sleeve(prices)
        for ticker, w in sleeve.items():
            out[str(ticker)] = float(equity * w)
        if haven is not None and 1.0 - equity > 0.0:
            out[haven] = float(1.0 - equity)
        return out
