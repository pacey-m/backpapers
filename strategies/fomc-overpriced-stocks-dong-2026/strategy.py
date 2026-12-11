"""Overpriced stocks on FOMC announcement days.

Paper: Dong, X. and Sheng, J., "FOMC Announcements, Short Selling, and Asset
Pricing Anomalies", SSRN working paper 3046036. doi:10.2139/ssrn.3046036

Rules (meta.json "rules"):
1. FOMC announcement days are the second day of each scheduled FOMC meeting,
   hard-coded in the code (2017-2026, listed in FOMC_DATES below).
2. The holding period is the announcement day itself, from the close of the
   session before the announcement to the close of the announcement day.
   Because orders fill at the next session's close, the code decides on the
   session two sessions before the announcement day (the entry decision) and
   on the session one session before it (the exit decision).
3. On the entry decision date, use the price history of that day's S&P 500
   members. Drop stocks with fewer than 252 valid closes or any missing close
   in the last 63 sessions.
4. For each remaining stock, compute three signals. (a) Idiosyncratic
   volatility: the standard deviation of residuals from an OLS regression of
   the stock's daily returns on SPY daily returns over the last 63 sessions.
   (b) MAX: the largest single daily return over the last 21 sessions.
   (c) Momentum: the return from 252 sessions ago to 21 sessions ago.
5. Convert each signal into a cross-sectional percentile rank, oriented so
   that higher means more overpriced: high IVOL, high MAX and low momentum.
   The overpricing score is the average of the three ranks.
6. Go long the top decile by overpricing score in equal weights, together
   summing to +100% of NAV, and short SPY at -100% of NAV. Gross exposure is 2.
7. On the exit decision date, the session immediately before the announcement
   day, set all weights to 0. The exit fills at the announcement day's close.
8. On all other dates, return 'no change'; the portfolio is flat apart from
   the FOMC holding window. Uninvested cash earns nothing.

Implementation notes
* ``prices`` never contains future sessions, so the entry and exit decision
  dates are computed from the hard-coded FOMC dates by stepping back 2 and 1
  weekdays (numpy busday_offset). Every listed date was checked: no NYSE
  holiday or closure falls on either of the two weekdays before any of them,
  so weekdays equal NYSE sessions here.
* Simple daily returns (pct_change). The 63-session regression uses the last
  63 daily returns; any stock whose close is missing in that span (or the
  close it starts from) is dropped, as is any stock with a NaN signal.
  "252 valid closes" is counted over the lookback window. Momentum is
  close[t-21] / close[t-252] - 1, which needs 253 rows.
* IVOL uses the sample standard deviation (ddof=1) of OLS residuals; the
  ddof choice does not change the ranking.
* Percentile ranks use pandas rank(pct=True) over the eligible stocks.
  Decile size = floor(N/10), at least 1; ties in the score are broken by
  ticker (alphabetical).
* The FOMC list ends in 2026; after it runs out the strategy stays flat.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

HEDGE = "SPY"
MIN_VALID = 252
IVOL_WINDOW = 63
MAX_WINDOW = 21
MOM_LONG = 252
MOM_SKIP = 21
LONG_GROSS = 1.0
HEDGE_WEIGHT = -1.0

FOMC_DATES = [
    "2017-02-01", "2017-03-15", "2017-05-03", "2017-06-14", "2017-07-26", "2017-09-20", "2017-11-01", "2017-12-13",
    "2018-01-31", "2018-03-21", "2018-05-02", "2018-06-13", "2018-08-01", "2018-09-26", "2018-11-08", "2018-12-19",
    "2019-01-30", "2019-03-20", "2019-05-01", "2019-06-19", "2019-07-31", "2019-09-18", "2019-10-30", "2019-12-11",
    "2020-01-29", "2020-04-29", "2020-06-10", "2020-07-29", "2020-09-16", "2020-11-05", "2020-12-16",
    "2021-01-27", "2021-03-17", "2021-04-28", "2021-06-16", "2021-07-28", "2021-09-22", "2021-11-03", "2021-12-15",
    "2022-01-26", "2022-03-16", "2022-05-04", "2022-06-15", "2022-07-27", "2022-09-21", "2022-11-02", "2022-12-14",
    "2023-02-01", "2023-03-22", "2023-05-03", "2023-06-14", "2023-07-26", "2023-09-20", "2023-11-01", "2023-12-13",
    "2024-01-31", "2024-03-20", "2024-05-01", "2024-06-12", "2024-07-31", "2024-09-18", "2024-11-07", "2024-12-18",
    "2025-01-29", "2025-03-19", "2025-05-07", "2025-06-18", "2025-07-30", "2025-09-17", "2025-10-29", "2025-12-10",
    "2026-01-28", "2026-03-18", "2026-04-29", "2026-06-17", "2026-07-29", "2026-09-16", "2026-10-28", "2026-12-09",
]

_FOMC = np.array(FOMC_DATES, dtype="datetime64[D]")
ENTRY_DATES = frozenset(pd.Timestamp(d) for d in np.busday_offset(_FOMC, -2, roll="backward"))
EXIT_DATES = frozenset(pd.Timestamp(d) for d in np.busday_offset(_FOMC, -1, roll="backward"))


class Strategy(BaseStrategy):
    universe = ["SP500", "SPY"]
    rebalance = "D"
    lookback = 260

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        day = pd.Timestamp(ctx.date).normalize()
        if day in EXIT_DATES:
            return {}
        if day not in ENTRY_DATES:
            return None
        if HEDGE not in prices.columns or len(prices) < MOM_LONG + 1:
            return None

        stocks = prices.drop(columns=[HEDGE])
        enough = stocks.notna().sum() >= MIN_VALID
        recent_ok = stocks.iloc[-(IVOL_WINDOW + 1):].notna().all()
        stocks = stocks.loc[:, enough & recent_ok]
        if stocks.shape[1] == 0:
            return None

        rets = stocks.pct_change(fill_method=None)
        mkt = prices[HEDGE].pct_change(fill_method=None)

        # (a) IVOL: residual std of OLS on SPY over the last 63 returns
        r = rets.iloc[-IVOL_WINDOW:]
        m = mkt.iloc[-IVOL_WINDOW:]
        m_dev = m - m.mean()
        r_dev = r - r.mean()
        beta = r_dev.mul(m_dev, axis=0).sum() / float((m_dev ** 2).sum())
        resid = r_dev - np.outer(m_dev.to_numpy(), beta.to_numpy())
        ivol = resid.std(ddof=1)

        # (b) MAX over the last 21 returns
        max_ret = rets.iloc[-MAX_WINDOW:].max(skipna=False)

        # (c) Momentum from t-252 to t-21
        mom = stocks.iloc[-(MOM_SKIP + 1)] / stocks.iloc[-(MOM_LONG + 1)] - 1.0

        signals = pd.DataFrame({"ivol": ivol, "max": max_ret, "mom": mom})
        signals = signals.replace([np.inf, -np.inf], np.nan).dropna()
        if signals.empty:
            return None

        score = (
            signals["ivol"].rank(pct=True)
            + signals["max"].rank(pct=True)
            + signals["mom"].rank(pct=True, ascending=False)
        ) / 3.0

        table = pd.DataFrame({"score": score, "ticker": score.index.astype(str)})
        table = table.sort_values(["score", "ticker"], ascending=[False, True])
        k = max(1, len(table) // 10)
        picks = list(table.index[:k])

        w = LONG_GROSS / k
        out: dict[str, float] = {str(t): float(w) for t in picks}
        out[HEDGE] = float(HEDGE_WEIGHT)
        return out
