"""Statistical arbitrage: sector-hedged residual reversal in S&P 500 stocks.

Paper: Elangovan, S. (2026), "Predictable but Not Tradeable: A Pre-Registered
Test of Retail Trading Strategies on US Stocks, Futures and Options,
2016-2026", Zenodo. doi:10.5281/zenodo.25451118

Rules (meta.json "rules"):
1. Run every session on the daily closes of the S&P 500 members on that date.
   A stock is eligible if it has a valid close on each of the last 253 sessions.
2. Assign each eligible stock one sector ETF from XLB, XLE, XLF, XLI, XLK, XLP,
   XLU, XLV and XLY: the one whose daily simple returns have the highest
   correlation with the stock's over the last 252 returns.
3. For each eligible stock, regress its last 60 daily returns on its ETF's
   returns by OLS with an intercept, giving beta and residuals e1..e60. Form the
   cumulative residual Xk = e1 + ... + ek.
4. Fit X(k+1) = c + b*X(k) + noise by least squares on the 59 pairs. Keep the
   stock only if 0 < b < 0.9672. Set m = c/(1-b) and
   sigma_eq = sqrt(var(noise)/(1-b*b)).
5. Score s = (X60 - (m - mbar))/sigma_eq, where mbar is the average m across all
   stocks kept that day and X60 is the last cumulative residual.
6. Exits: close a long when s rises above -0.50, and close a short when s falls
   below +0.75. Also close a position whose stock is no longer eligible, fails
   the mean-reversion filter or has left the index. No stop-loss, no time limit.
7. Entries: open a position only in a stock not already held whose adjusted
   close on the decision date is above $5. Among these, open a long when
   s < -1.25 and a short when s > +1.25. At most 25 longs and 25 shorts at once;
   with more candidates than free places, take the largest absolute s first.
8. Each open stock position has a weight of 2% of NAV (positive long, negative
   short), hedged with minus (stock weight times current beta) in its sector
   ETF; hedges are netted by ETF. If the sum of absolute weights exceeds 2,
   scale all weights down proportionally to 2. Unused capital stays in cash.
9. If no stock position is opened or closed on a session, return no change.

Implementation notes
* The last 253 closes give the 252 returns for the sector assignment; the last
  60 of those returns are used for the regression and beta.
* var(noise) is the sum of squared AR residuals divided by 59 - 2. Stocks with
  (numerically) zero residual variance are skipped.
* Correlation ties go to the first ETF in the list; score ties go to the first
  ticker alphabetically.
* Exits are applied before free places are filled. A stock closed on a session
  is not reopened on the same session, because only stocks not held at the
  decision are candidates.
* Open positions are the non-zero stock weights in ctx.holdings. ETF holdings
  are hedges only and are recomputed from those stocks. When a trade occurs,
  every kept stock is reset to 2% with its current sign.
* The gross limit is applied with a negligible margin below 2 so that floating
  point rounding cannot exceed it.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

ETFS = ["XLB", "XLE", "XLF", "XLI", "XLK", "XLP", "XLU", "XLV", "XLY"]
HISTORY = 253
REG_DAYS = 60
B_MAX = 0.9672
VAR_EPS = 1e-20
ENTRY_SCORE = 1.25
EXIT_LONG = -0.50
EXIT_SHORT = 0.75
MIN_PRICE = 5.0
MAX_PER_SIDE = 25
POSITION = 0.02
MAX_GROSS = 2.0
GROSS_MARGIN = 1e-9


def _valid_columns(values: np.ndarray) -> np.ndarray:
    """True for columns with a finite, positive close on every row."""
    return (np.isfinite(values) & (values > 0.0)).all(axis=0)


def _signals(window: pd.DataFrame, stocks: list[str], etfs: list[str]) -> pd.DataFrame:
    """Score, beta, sector ETF and close of every stock passing rules 1-4."""
    empty = pd.DataFrame(columns=["score", "beta", "etf", "price"])
    values = window[stocks].to_numpy(dtype=float)
    eligible = _valid_columns(values)
    names = np.array(stocks, dtype=object)[eligible]
    if len(names) == 0 or not etfs:
        return empty

    closes = values[:, eligible]
    etf_closes = window[etfs].to_numpy(dtype=float)
    stock_ret = closes[1:] / closes[:-1] - 1.0
    etf_ret = etf_closes[1:] / etf_closes[:-1] - 1.0

    # Sector ETF: highest return correlation over the 252 returns.
    stock_dev = stock_ret - stock_ret.mean(axis=0)
    etf_dev = etf_ret - etf_ret.mean(axis=0)
    with np.errstate(divide="ignore", invalid="ignore"):
        stock_unit = stock_dev / np.sqrt((stock_dev ** 2).sum(axis=0))
        etf_unit = etf_dev / np.sqrt((etf_dev ** 2).sum(axis=0))
        corr = stock_unit.T @ etf_unit
    has_corr = np.isfinite(corr).any(axis=1)
    choice = np.where(np.isfinite(corr), corr, -np.inf).argmax(axis=1)

    # OLS on the sector ETF, then AR(1) on the cumulative residual.
    y = stock_ret[-REG_DAYS:]
    x = etf_ret[-REG_DAYS:][:, choice]
    x_dev = x - x.mean(axis=0)
    y_dev = y - y.mean(axis=0)
    with np.errstate(divide="ignore", invalid="ignore"):
        beta = (x_dev * y_dev).sum(axis=0) / (x_dev ** 2).sum(axis=0)
        cum = np.cumsum(y_dev - beta * x_dev, axis=0)
        lag, lead = cum[:-1], cum[1:]
        lag_dev = lag - lag.mean(axis=0)
        lead_dev = lead - lead.mean(axis=0)
        b = (lag_dev * lead_dev).sum(axis=0) / (lag_dev ** 2).sum(axis=0)
        c = lead.mean(axis=0) - b * lag.mean(axis=0)
        noise = lead - c - b * lag
        noise_var = (noise ** 2).sum(axis=0) / (len(lag) - 2)

    keep = has_corr & (b > 0.0) & (b < B_MAX) & (noise_var > VAR_EPS)
    if not keep.any():
        return empty

    m = c[keep] / (1.0 - b[keep])
    sigma_eq = np.sqrt(noise_var[keep] / (1.0 - b[keep] ** 2))
    score = (cum[-1, keep] - (m - m.mean())) / sigma_eq

    return pd.DataFrame(
        {
            "score": score,
            "beta": beta[keep],
            "etf": [etfs[i] for i in choice[keep]],
            "price": closes[-1, keep],
        },
        index=names[keep],
    )


class Strategy(BaseStrategy):
    universe = ["SP500", "XLB", "XLE", "XLF", "XLI", "XLK", "XLP", "XLU", "XLV", "XLY"]
    rebalance = "D"
    lookback = HISTORY

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        if len(prices) < HISTORY:
            return None
        window = prices.iloc[-HISTORY:]
        etfs = [
            t for t in ETFS
            if t in window.columns and bool(_valid_columns(window[[t]].to_numpy(dtype=float))[0])
        ]
        stocks = [t for t in window.columns if t not in ETFS]
        signals = _signals(window, stocks, etfs)
        score = signals["score"].to_dict()
        price = signals["price"].to_dict()

        # Exits. A held stock without a score is ineligible, filtered out or gone.
        held = {t: w for t, w in ctx.holdings.items() if t not in ETFS and w != 0.0}
        sides: dict[str, float] = {}
        closed = 0
        for ticker, weight in sorted(held.items()):
            side = 1.0 if weight > 0.0 else -1.0
            if (
                ticker not in score
                or (side > 0.0 and score[ticker] > EXIT_LONG)
                or (side < 0.0 and score[ticker] < EXIT_SHORT)
            ):
                closed += 1
            else:
                sides[ticker] = side

        # Entries into the free places, most extreme scores first.
        new = [t for t in score if t not in held and price[t] > MIN_PRICE]
        longs = sorted((t for t in new if score[t] < -ENTRY_SCORE), key=lambda t: (score[t], t))
        shorts = sorted((t for t in new if score[t] > ENTRY_SCORE), key=lambda t: (-score[t], t))
        free_long = max(MAX_PER_SIDE - sum(1 for s in sides.values() if s > 0.0), 0)
        free_short = max(MAX_PER_SIDE - sum(1 for s in sides.values() if s < 0.0), 0)
        longs = longs[:free_long]
        shorts = shorts[:free_short]

        if closed == 0 and not longs and not shorts:
            return None

        sides.update({t: 1.0 for t in longs})
        sides.update({t: -1.0 for t in shorts})

        # Stock weights plus sector hedges netted by ETF.
        target: dict[str, float] = {}
        hedges: dict[str, float] = {}
        for ticker, side in sides.items():
            weight = side * POSITION
            etf = signals.at[ticker, "etf"]
            target[ticker] = float(weight)
            hedges[etf] = hedges.get(etf, 0.0) - weight * float(signals.at[ticker, "beta"])
        target.update({etf: float(w) for etf, w in hedges.items()})

        gross = sum(abs(w) for w in target.values())
        if gross > MAX_GROSS:
            scale = (MAX_GROSS - GROSS_MARGIN) / gross
            target = {t: w * scale for t, w in target.items()}
        return target
