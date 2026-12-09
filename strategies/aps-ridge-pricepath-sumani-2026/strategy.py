"""Augmented Price-path Signal (ridge proxy) on S&P 500 stocks.

Paper: Sumani, S., Jain, S., Agrawal, D. and Ramtani, P. (2026), "APS:
Multi-resolution Neural and Linear Price-path Signals beyond Momentum in Large
U.S. Stocks", SSRN Working Paper. doi:10.2139/ssrn.7692102

Rules (meta.json "rules"):
1. Universe: on each month-end decision date, the S&P 500 members of that date
   with a full 252-session price history up to the decision date. SPY daily
   closes serve as the market return series and SPY is never traded (weight 0).
2. Feature date: a month-end session (last session of a calendar month).
   Compute eleven features per stock from daily adjusted closes up to and
   including that session: (1) return over the last 21 sessions; (2) return
   from session t-63 to t-21; (3) return from t-126 to t-63; (4) return from
   t-252 to t-126; (5) return over the last 5 sessions; (6) standard deviation
   of daily returns over the last 21 sessions; (7) standard deviation of daily
   returns over the last 63 sessions; (8) close divided by the maximum close of
   the last 252 sessions, minus 1; (9) maximum daily return over the last 21
   sessions; (10) OLS beta of daily stock returns on daily SPY returns over the
   last 60 sessions; (11) standard deviation of the residuals of that regression.
3. Feature normalisation: on each feature date, convert each feature to its
   cross-sectional rank among the stocks with all features available, scaled
   to [-0.5, 0.5] (rank/(N-1) - 0.5, average ranks for ties).
4. Target: for each stock and each feature date, the return from that
   month-end close to the next month-end close, converted to a cross-sectional
   rank in [-0.5, 0.5].
5. Training: at decision date T, use the 10 most recent month-end feature dates
   whose next month-end is at or before T. Pool all (stock, month)
   observations, using every stock with complete features and a target. Fit a
   ridge regression without intercept, lambda = 1.0 * n_obs:
   beta = (X'X + lambda*I)^-1 X'y.
6. Prediction: the 11 normalised features at T for the current members;
   score = features times beta.
7. Portfolio: top decile (floor(10%) of N, at least 1) long in equal weights
   summing to +1.0, bottom decile short in equal weights summing to -1.0.
   All other stocks and SPY get weight 0.
8. Holdings are kept until the next month-end decision. If fewer than 6
   training cross-sections are available (warm-up), return no positions.

Implementation notes
* Month-ends are the last row of each calendar month in the window; the
  decision date T is always the last row (the engine's forced first decision
  is not a true month-end; T stands in for it there).
* "Full 252-session history" = 253 non-NaN closes ending at the feature date
  (needed for feature 4). Features at each training date use only the window
  ending at that date.
* Rank (rule 3): features are ranked among stocks with all 11 features finite;
  the target is then ranked among those stocks that also have a target.
* Standard deviations use ddof=1 (any constant ddof leaves ranks unchanged).
  Daily returns are simple returns.
* Training uses the current decision date's index members (the columns of
  ``prices``), as noted in the replication deviations.
* Score ties are broken by ticker name, so results are deterministic.
* lookback = 500 sessions: 253 rows for the oldest training date's features
  plus about 10 months of training dates.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

MARKET = "SPY"
HISTORY = 252          # sessions of history needed (253 closes)
TRAIN_MONTHS = 10
MIN_TRAIN_MONTHS = 6
RIDGE_LAMBDA = 1.0     # times the number of observations
DECILE = 0.10
BETA_WINDOW = 60


def _rank_scaled(df: pd.DataFrame | pd.Series) -> pd.DataFrame | pd.Series:
    n = len(df)
    return (df.rank(method="average") - 1.0) / (n - 1) - 0.5


class Strategy(BaseStrategy):
    universe = ["SP500", "SPY"]
    rebalance = "M"
    lookback = 500

    def _features(self, prices: pd.DataFrame, pos: int) -> pd.DataFrame:
        """Raw features at row ``pos`` for stocks with 253 valid closes."""
        window = prices.iloc[pos - HISTORY: pos + 1]
        spy = window[MARKET].to_numpy(dtype=float)
        stocks = window.drop(columns=[MARKET])
        cols = stocks.columns[stocks.notna().all().to_numpy()]
        P = stocks[cols].to_numpy(dtype=float)
        if P.shape[1] == 0 or not np.all(np.isfinite(spy)):
            return pd.DataFrame()
        with np.errstate(divide="ignore", invalid="ignore"):
            R = P[1:] / P[:-1] - 1.0
            m = spy[1:] / spy[:-1] - 1.0
            last = P[-1]
            x = m[-BETA_WINDOW:]
            Y = R[-BETA_WINDOW:]
            xc = x - x.mean()
            Yc = Y - Y.mean(axis=0)
            sxx = float(xc @ xc)
            beta = (xc @ Yc) / sxx if sxx > 0 else np.full(P.shape[1], np.nan)
            resid = Yc - np.outer(xc, beta)
            feats = {
                "r21": last / P[-22] - 1.0,
                "r63_21": P[-22] / P[-64] - 1.0,
                "r126_63": P[-64] / P[-127] - 1.0,
                "r252_126": P[-127] / P[-253] - 1.0,
                "r5": last / P[-6] - 1.0,
                "sd21": R[-21:].std(axis=0, ddof=1),
                "sd63": R[-63:].std(axis=0, ddof=1),
                "hi252": last / P[-252:].max(axis=0) - 1.0,
                "max21": R[-21:].max(axis=0),
                "beta": beta,
                "ivol": resid.std(axis=0, ddof=1),
            }
        df = pd.DataFrame(feats, index=cols)
        df = df.replace([np.inf, -np.inf], np.nan).dropna()
        return df

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        out: dict[str, float] = {MARKET: 0.0}
        n_rows = len(prices)
        if n_rows < HISTORY + 1 or MARKET not in prices.columns:
            return out

        rows = pd.Series(np.arange(n_rows), index=prices.index)
        me_pos = rows.groupby(prices.index.to_period("M")).max().to_numpy()
        t_pos = n_rows - 1

        # Training cross-sections: feature date i with next month-end j <= T.
        pairs = [
            (int(me_pos[k]), int(me_pos[k + 1]))
            for k in range(len(me_pos) - 1)
            if me_pos[k] >= HISTORY and me_pos[k + 1] <= t_pos
        ][-TRAIN_MONTHS:]

        xs: list[np.ndarray] = []
        ys: list[np.ndarray] = []
        for i, j in pairs:
            raw = self._features(prices, i)
            if len(raw) < 2:
                continue
            feats = _rank_scaled(raw)
            with np.errstate(divide="ignore", invalid="ignore"):
                target = prices.iloc[j][feats.index] / prices.iloc[i][feats.index] - 1.0
            target = target.replace([np.inf, -np.inf], np.nan).dropna()
            if len(target) < 2:
                continue
            xs.append(feats.loc[target.index].to_numpy(dtype=float))
            ys.append(_rank_scaled(target).to_numpy(dtype=float))

        if len(xs) < MIN_TRAIN_MONTHS:
            return out

        X = np.vstack(xs)
        y = np.concatenate(ys)
        lam = RIDGE_LAMBDA * X.shape[0]
        beta = np.linalg.solve(X.T @ X + lam * np.eye(X.shape[1]), X.T @ y)

        raw_now = self._features(prices, t_pos)
        if len(raw_now) < 2:
            return out
        feats_now = _rank_scaled(raw_now)
        score = pd.Series(feats_now.to_numpy(dtype=float) @ beta, index=feats_now.index)
        score = score[np.isfinite(score.to_numpy())]

        n = len(score)
        k = max(1, int(math.floor(DECILE * n)))
        if n < 2 * k:
            return out
        ranked = (
            pd.DataFrame({"ticker": score.index.astype(str), "score": score.to_numpy()})
            .sort_values(["score", "ticker"], ascending=[False, True], kind="mergesort")
        )
        longs = ranked["ticker"].iloc[:k].tolist()
        shorts = ranked["ticker"].iloc[-k:].tolist()
        for t in longs:
            out[t] = 1.0 / k
        for t in shorts:
            out[t] = -1.0 / k
        return out
