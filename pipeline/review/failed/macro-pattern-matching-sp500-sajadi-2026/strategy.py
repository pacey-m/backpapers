"""Macro pattern-matching stock selection (long-short S&P 500).

Paper: Sajadi, S. M. A., Barak, S. and Fereydooni, A. (2026), "Online Portfolio
Selection Using Macroeconomic Pattern Matching", Journal of Economic Dynamics
and Control. doi:10.1016/j.jedc.2026.105480

Rules (meta.json "rules"):
1. Universe: S&P 500 members on each decision date. Use the trailing 500
   sessions of adjusted closes. Macro proxies: daily returns of TLT (rates),
   USO (oil), UUP (dollar) and the daily change in ln(^VIX) (risk/uncertainty).
2. Decide on the last session of each month. Require stocks to have a full
   500-session history; drop others.
3. Step 1 (asymmetry screen): for each stock, regress its daily returns on the
   four macro series with a separate coefficient for each series' positive-day
   part and negative-day part (x+ = max(x,0), x- = min(x,0)). Asymmetry score =
   sum over factors of |beta+ - beta-|. Keep the 50% of stocks with the highest
   score.
4. Step 2 (clustering): rank the kept stocks by asymmetry score. Sequentially
   accept a stock only if its daily-return correlation (over the 500 sessions)
   with every already accepted stock is below 0.6. Stop at 60 accepted stocks
   or when the list is exhausted. These are the candidates.
5. Step 3a (macro analog search): define the macro state at day t as the vector
   of trailing 21-session cumulative returns of TLT, USO, UUP and the
   21-session change in ln(^VIX), each divided by its standard deviation over
   the window. Compute this state for every day t in the window with at least
   21 sessions of forward data and not within the last 42 sessions. Find the 40
   days with the smallest Euclidean distance to today's state.
6. Step 3b (stock behaviour in analogs): for each candidate, compute the average
   forward 21-session return starting at each analog day (entry at close of the
   analog day). Score = that mean divided by the standard deviation of those
   forward returns across analogs (floor 1e-6).
7. Portfolio: long the 20 candidates with the highest score at +1/20 NAV each,
   short the 20 with the lowest score at -1/20 NAV each (gross 2, dollar
   neutral). If fewer than 40 candidates exist, use the top and bottom quarter
   of candidates, equal weighted, gross 2. Macro tickers always have weight 0.
   Hold until the next month-end.

Implementation notes
* All returns are log returns (extraction notes). Macro and stock series are
  aligned on dates by dropping sessions where any macro proxy is missing (inner
  join); a stock with any NaN (or non-positive price) in that window is dropped.
* The regression includes an intercept (simplest standard reading) and is
  solved by least squares (np.linalg.lstsq), which handles singular designs.
* "Keep the 50%": floor(N/2) stocks (at least 1). Ties are broken by ticker.
* Macro state: 21-session cumulative log change, standardised by its sample
  standard deviation (ddof=1) over all days in the window where it is defined.
  Analog days are row positions i with 21 <= i <= n-43 (today is n-1), so each
  has 21 forward sessions and is outside the last 42 sessions. If fewer than 40
  such days exist, all are used; distance ties go to the earlier day.
* The forward-return standard deviation uses ddof=1; when undefined (a single
  analog) or below 1e-6 it is floored at 1e-6.
* Weights are multiplied by (1 - 1e-12) so floating-point rounding can never
  push gross exposure above the engine's limit of 2.0.
* The forced first decision is not a month-end; it is treated like any other.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

MACRO = ["TLT", "USO", "UUP", "^VIX"]
WINDOW = 500
KEEP_FRACTION = 0.5
CORR_LIMIT = 0.6
MAX_CANDIDATES = 60
STATE_LEN = 21
FORWARD = 21
EXCLUDE_RECENT = 42
N_ANALOGS = 40
STD_FLOOR = 1e-6
N_SIDE = 20
SAFETY = 1.0 - 1e-12


class Strategy(BaseStrategy):
    universe = ["SP500", "TLT", "USO", "UUP", "^VIX"]
    rebalance = "M"
    lookback = WINDOW

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        flat = {t: 0.0 for t in MACRO}
        if any(t not in prices.columns for t in MACRO):
            return flat
        macro_px = prices[MACRO].dropna()
        macro_px = macro_px[(macro_px > 0).all(axis=1)]
        n = len(macro_px)
        if n < WINDOW or n - 1 - EXCLUDE_RECENT < STATE_LEN:
            return flat

        stocks = [c for c in prices.columns if c not in MACRO]
        stock_px = prices.loc[macro_px.index, stocks]
        ok = stock_px.notna().all() & (stock_px > 0).all()
        stock_px = stock_px.loc[:, ok[ok].index]
        stock_px = stock_px[sorted(stock_px.columns)]
        if stock_px.shape[1] < 2:
            return flat

        log_m = np.log(macro_px)
        log_s = np.log(stock_px)
        x = log_m.diff().iloc[1:].to_numpy()
        y = log_s.diff().iloc[1:].to_numpy()
        tickers = list(stock_px.columns)

        # Step 1: asymmetric-beta regression with intercept.
        design = np.column_stack([np.ones(len(x)), np.maximum(x, 0.0), np.minimum(x, 0.0)])
        beta, *_ = np.linalg.lstsq(design, y, rcond=None)
        k = len(MACRO)
        asym = np.abs(beta[1:1 + k] - beta[1 + k:1 + 2 * k]).sum(axis=0)
        asym = np.nan_to_num(asym, nan=-np.inf)
        order = sorted(range(len(tickers)), key=lambda i: (-asym[i], tickers[i]))
        n_keep = max(1, int(np.floor(len(tickers) * KEEP_FRACTION)))
        kept = order[:n_keep]

        # Step 2: greedy correlation filter.
        corr = np.corrcoef(y[:, kept].T) if len(kept) > 1 else np.ones((1, 1))
        accepted: list[int] = []
        for j in range(len(kept)):
            if all(corr[j, a] < CORR_LIMIT for a in accepted):
                accepted.append(j)
                if len(accepted) >= MAX_CANDIDATES:
                    break
        cand_idx = [kept[j] for j in accepted]

        # Step 3a: macro analog search.
        cum = (log_m - log_m.shift(STATE_LEN)).iloc[STATE_LEN:]
        std = cum.std(ddof=1)
        if not np.all(np.isfinite(std.to_numpy())) or (std <= 0).any():
            return flat
        z = (log_m - log_m.shift(STATE_LEN)).to_numpy() / std.to_numpy()
        today = z[-1]
        valid = np.arange(STATE_LEN, n - EXCLUDE_RECENT)
        dist = np.sqrt(((z[valid] - today) ** 2).sum(axis=1))
        analogs = valid[np.argsort(dist, kind="stable")[:N_ANALOGS]]

        # Step 3b: forward 21-session log returns of candidates after analogs.
        lp = log_s.to_numpy()[:, cand_idx]
        fwd = lp[analogs + FORWARD] - lp[analogs]
        mean = fwd.mean(axis=0)
        sd = fwd.std(axis=0, ddof=1) if len(analogs) > 1 else np.zeros(len(cand_idx))
        sd = np.maximum(np.nan_to_num(sd, nan=0.0), STD_FLOOR)
        score = mean / sd

        # Portfolio.
        names = [tickers[i] for i in cand_idx]
        m = len(names)
        side = N_SIDE if m >= 2 * N_SIDE else m // 4
        if side == 0:
            return flat
        ranked = sorted(range(m), key=lambda i: (-score[i], names[i]))
        w = SAFETY / side
        out: dict[str, float] = dict(flat)
        for i in ranked[:side]:
            out[names[i]] = float(w)
        for i in ranked[-side:]:
            out[names[i]] = float(-w)
        return out
