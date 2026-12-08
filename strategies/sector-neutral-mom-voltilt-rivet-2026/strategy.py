"""Sector-neutral momentum with a volatility tilt (top 25, S&P 500).

Paper: Rivet, A. (2026), "Sector-Neutral Momentum with a Volatility Tilt",
SSRN working paper 7714378. doi:10.2139/ssrn.7714378

Rules (meta.json "rules"):
1. Universe: on each decision date, the S&P 500 members of that date that have
   a valid close on that date and a full 253 sessions of prior closes.
2. Sector assignment (proxy for two-digit SIC industries): for each stock,
   compute the correlation of its daily returns with the daily returns of each
   of XLB, XLE, XLF, XLI, XLK, XLP, XLU, XLV, XLY over the last 252 sessions.
   Assign the stock to the ETF with the highest correlation.
3. Momentum: close 21 sessions ago divided by close 252 sessions ago, minus 1
   (twelve-month return skipping the most recent month).
4. Sector neutralisation: subtract from each stock's momentum the mean momentum
   of all universe stocks in the same sector. If a sector has fewer than 3
   stocks, subtract the cross-sectional mean of the whole universe instead.
5. Standardise the demeaned momentum into a cross-sectional z-score (subtract
   the mean, divide by the standard deviation across the universe).
6. Volatility: standard deviation of each stock's daily returns over the last
   252 sessions. Stocks in the top quintile of this volatility (at or above the
   80th cross-sectional percentile) have 0.5 subtracted from their z-score.
7. Select the 25 stocks with the highest final score and give each a weight of
   1/25 (4%). All other stocks and the sector ETFs get weight 0. The portfolio
   is long-only and fully invested.
8. Rebalancing: form the portfolio on the first decision date, then rebuild it
   every 10 sessions counted from the last rebalance. On all other sessions
   return 'no change'.
9. If a held stock stops having prices (for example it is delisted), its weight
   is dropped at the next decision date, and the freed capital stays in cash
   until the next 10-session rebalance.

Implementation notes
* Statelessness: the 10-session schedule is recovered from ctx.entry_date.
  Positions are only ever opened at a rebalance, so every entry date is the
  execution session (decision + EXEC_LAG = 1 session) of some rebalance. The
  most recent entry date E therefore lies on the rebalance grid, and a decision
  date t is a rebalance date when (sessions after E up to t + 1) is a multiple
  of 10. This holds even when a rebalance changes no names (E then is an older
  grid point). With no holdings (first decision, or every holding gone) the
  portfolio is formed at once. If E is older than the price window (practically
  never with a 300-session window), the strategy rebalances.
* Eligibility: the last 254 closes (today plus 253 prior) must all be present
  and positive; other stocks are skipped. The nine sector ETFs are signal-only
  and never receive weight.
* Correlations use the last 252 daily returns; ties between ETFs go to the
  first in the order XLB, XLE, ..., XLY. Stocks with zero return variance are
  excluded (correlation undefined).
* z-score and volatility use the sample standard deviation (ddof=1). The 80th
  percentile is pandas' linear-interpolation quantile over eligible stocks.
* Score ties are broken by ticker (alphabetical). With fewer than 25 eligible
  stocks, all of them are held in equal weight.
* Delisted / removed stocks are closed by the engine; on non-rebalance days the
  strategy returns None, so freed capital stays in cash (rule 9).
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

SECTOR_ETFS = ["XLB", "XLE", "XLF", "XLI", "XLK", "XLP", "XLU", "XLV", "XLY"]
CORR_WINDOW = 252          # daily returns used for sector correlation and volatility
MOM_LONG = 252             # close 252 sessions ago
MOM_SKIP = 21              # close 21 sessions ago
REQUIRED_ROWS = 254        # today's close plus 253 prior closes
MIN_SECTOR_SIZE = 3
VOL_QUANTILE = 0.80
VOL_PENALTY = 0.5
N_HOLD = 25
PERIOD = 10                # sessions between rebalances
EXEC_LAG = 1               # orders fill at the next session's close


class Strategy(BaseStrategy):
    universe = ["SP500"] + SECTOR_ETFS
    rebalance = "D"
    lookback = 300

    def _rebalance_due(self, prices: pd.DataFrame, ctx: Context) -> bool:
        held = [t for t, w in ctx.holdings.items() if w != 0.0 and t in ctx.entry_date]
        if not held:
            return True
        last_entry = max(pd.Timestamp(ctx.entry_date[t]) for t in held)
        if last_entry < prices.index[0]:
            return True
        n = int((prices.index > last_entry).sum())
        return (n + EXEC_LAG) % PERIOD == 0

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        if not self._rebalance_due(prices, ctx):
            return None
        if len(prices) < REQUIRED_ROWS:
            return {}

        window = prices.iloc[-REQUIRED_ROWS:]
        etfs = [e for e in SECTOR_ETFS if e in window.columns]
        stocks = [c for c in window.columns if c not in SECTOR_ETFS]
        if len(etfs) != len(SECTOR_ETFS) or window[etfs].isna().any().any():
            return {}

        stock_px = window[stocks]
        ok = stock_px.notna().all() & (stock_px > 0).all()
        stock_px = stock_px.loc[:, ok[ok].index]
        if stock_px.shape[1] == 0:
            return {}

        # Daily returns over the last 252 sessions.
        last_px = window.iloc[-(CORR_WINDOW + 1):]
        rets_s = stock_px.iloc[-(CORR_WINDOW + 1):].pct_change().iloc[1:]
        rets_e = last_px[etfs].pct_change().iloc[1:]

        vol = rets_s.std()
        rets_s = rets_s.loc[:, vol[vol > 0].index]
        vol = vol[rets_s.columns]
        if rets_s.shape[1] == 0:
            return {}

        # Sector = ETF with the highest return correlation.
        s = rets_s.to_numpy(dtype=float)
        e = rets_e.to_numpy(dtype=float)
        zs = (s - s.mean(axis=0)) / s.std(axis=0)
        ze = (e - e.mean(axis=0)) / e.std(axis=0)
        corr = zs.T @ ze / s.shape[0]
        sector = pd.Series(np.array(etfs)[np.argmax(corr, axis=1)], index=rets_s.columns)

        # 12-1 momentum.
        px = stock_px[rets_s.columns]
        mom = px.iloc[-(MOM_SKIP + 1)] / px.iloc[-(MOM_LONG + 1)] - 1.0

        # Sector neutralisation.
        sec_mean = mom.groupby(sector).transform("mean")
        sec_size = mom.groupby(sector).transform("size")
        demeaned = mom - sec_mean.where(sec_size >= MIN_SECTOR_SIZE, mom.mean())

        sd = demeaned.std()
        if not np.isfinite(sd) or sd <= 0:
            z = pd.Series(0.0, index=demeaned.index)
        else:
            z = (demeaned - demeaned.mean()) / sd

        # Volatility penalty.
        threshold = vol.quantile(VOL_QUANTILE)
        score = z - VOL_PENALTY * (vol >= threshold).astype(float)

        ranked = pd.DataFrame({"ticker": score.index, "score": score.to_numpy()})
        ranked = ranked[np.isfinite(ranked["score"])]
        ranked = ranked.sort_values(["score", "ticker"], ascending=[False, True])
        chosen = list(ranked["ticker"].iloc[:N_HOLD])
        if not chosen:
            return {}
        w = 1.0 / len(chosen)
        return {str(t): float(w) for t in chosen}
