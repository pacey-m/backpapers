"""Cointegration pairs trading on S&P 500 stocks.

Paper: Huck, N. (2015), "Pairs trading: does volatility timing matter?",
Applied Economics. doi:10.1080/00036846.2015.1068923

Rules (meta.json "rules"):
1. Universe: S&P 500 members on each decision date (adjusted daily closes).
   Rebalance daily (D).
2. Formation dates: the first session of January and of July. On a formation
   date, use the previous 252 sessions of closes for stocks with complete
   history in that window. Any open positions are closed on the formation date
   and the pair list is replaced.
3. Pre-screen: normalise each stock's price to 1.0 at the window start. For all
   pairs compute the sum of squared differences of the normalised prices, and
   keep the 200 pairs with the smallest value.
4. Cointegration test (Engle-Granger): for each of the 200 pairs regress log
   price A on log price B with an intercept over the window, giving beta and the
   residual spread. Compute the Dickey-Fuller t-statistic of the residual
   (regress diff(resid) on lagged resid without a constant, no augmentation
   lags). Keep the 20 pairs with the most negative t-statistic, requiring
   t < -3.0. If fewer than 20 qualify, trade only those that do. Store each
   pair's beta, spread mean and spread standard deviation from the formation
   window.
5. Trading period: until the next formation date. Each day compute the pair's
   z-score = (current spread - formation mean) / formation std, with the
   spread = log A - beta*log B.
6. Entry when flat: if z > 2, short A and long B; if z < -2, long A and short B.
   Entry is only allowed while the pair's z-score has not already been beyond 2
   at the previous close, otherwise it counts as the same signal.
7. Exit: close the pair when z crosses 0 (mean reversion), or when |z| > 4
   (stop loss), or at the end of the trading period. After a stop-out, the pair
   stays closed until the next formation.
8. Sizing: each open pair uses 4% of NAV per leg (long leg +0.04, short leg
   -0.04), so the pair is dollar-neutral. Maximum gross exposure is
   20 pairs x 0.08 = 1.6. If a stock appears in several open pairs, its weights
   are summed. Idle capital is cash earning nothing.
9. Between signals, hold existing positions unchanged (return the weights of
   the open pairs). Delisted or missing stocks cause the pair to be closed.

Implementation notes
* The strategy keeps no state (the contract forbids it). On every call it finds
  the latest formation date F in the window (first session of a January or July
  month with 252 rows of history up to it), re-runs the pair selection on the
  252 sessions ending at and including F (the closes known on F), and replays
  each pair's entry/exit state machine from the session after F up to today.
  This gives the same result as carrying state, except that the candidate set is
  the decision date's index members (the engine only passes those columns): a
  stock that left the index since F is absent, so its pairs are closed (rule 9),
  and a stock added since F with complete prices over the window is a candidate.
  This can change the selected pair list mid-period; a documented deviation.
* Stock A is the alphabetically first ticker of a pair. Ties in the pre-screen
  and in the t-statistic ranking are broken by ticker order.
* Spread std uses the sample standard deviation (ddof=1).
* Entries are tested only on sessions after F; on F itself every position is
  closed. "Crosses 0" means z <= 0 for a short spread and z >= 0 for a long one.
  The stop is checked before the mean-reversion exit. A missing price (NaN) for
  either leg on any trading day closes the pair until the next formation.
  The entry rule is applied literally (an entry with |z| > 4 is allowed and is
  then stopped out at the next session if |z| is still above 4).
* All signals use daily closes. To avoid re-trading drift every day, a ticker
  whose target weight is unchanged since the previous session (and is already
  held with that sign) is kept with None; changed targets are sent, and held
  stocks with no open pair are closed with 0.0.
* lookback = 400 sessions: 252 for the formation window plus up to about 130
  sessions of trading period.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

WINDOW = 252
N_PRESCREEN = 200
N_PAIRS = 20
T_MAX = -3.0
ENTRY_Z = 2.0
STOP_Z = 4.0
LEG = 0.04
FORMATION_MONTHS = (1, 7)


def _df_tstat(resid: np.ndarray) -> float:
    """Dickey-Fuller t-statistic: diff(resid) on lagged resid, no constant."""
    lag = resid[:-1]
    dr = np.diff(resid)
    sxx = float((lag ** 2).sum())
    if sxx <= 0.0:
        return float("nan")
    gamma = float((lag * dr).sum()) / sxx
    err = dr - gamma * lag
    dof = len(dr) - 1
    if dof <= 0:
        return float("nan")
    s2 = float((err ** 2).sum()) / dof
    if s2 <= 0.0:
        return float("nan")
    return gamma / float(np.sqrt(s2 / sxx))


def _formation_position(index: pd.DatetimeIndex) -> int | None:
    months = np.asarray(index.month)
    latest = None
    for k in range(1, len(months)):
        if months[k] in FORMATION_MONTHS and months[k] != months[k - 1] and k >= WINDOW - 1:
            latest = k
    return latest


def _select_pairs(window: pd.DataFrame) -> list[tuple[str, str, float, float, float]]:
    ok = window.notna().all() & (window > 0).all()
    cols = sorted(str(c) for c in window.columns[ok.to_numpy()])
    if len(cols) < 2:
        return []
    p = window[cols].to_numpy(dtype=float)
    norm = p / p[0]
    sq = (norm ** 2).sum(axis=0)
    ssd = sq[:, None] + sq[None, :] - 2.0 * (norm.T @ norm)
    iu, ju = np.triu_indices(len(cols), 1)
    vals = ssd[iu, ju]
    order = np.lexsort((ju, iu, vals))[:N_PRESCREEN]

    logp = np.log(p)
    found = []
    for k in order:
        i, j = int(iu[k]), int(ju[k])
        y, x = logp[:, i], logp[:, j]
        xm = x - x.mean()
        vx = float((xm ** 2).sum())
        if vx <= 0.0:
            continue
        beta = float((xm * (y - y.mean())).sum()) / vx
        spread = y - beta * x
        mu = float(spread.mean())
        sd = float(spread.std(ddof=1))
        if not (np.isfinite(beta) and np.isfinite(sd)) or sd <= 0.0:
            continue
        t = _df_tstat(spread - mu)
        if np.isfinite(t) and t < T_MAX:
            found.append((t, i, j, beta, mu, sd))
    found.sort(key=lambda r: (r[0], r[1], r[2]))
    return [(cols[i], cols[j], beta, mu, sd) for (_, i, j, beta, mu, sd) in found[:N_PAIRS]]


def _pair_states(z: np.ndarray) -> np.ndarray:
    """Position per row of z (row 0 = formation date): +1 long spread, -1 short, 0 flat."""
    states = np.zeros(len(z), dtype=int)
    pos = 0
    dead = False
    for d in range(1, len(z)):
        zd = z[d]
        if dead:
            states[d] = 0
            continue
        if not np.isfinite(zd):
            pos, dead = 0, True
        elif pos != 0:
            if abs(zd) > STOP_Z:
                pos, dead = 0, True
            elif (pos == -1 and zd <= 0.0) or (pos == 1 and zd >= 0.0):
                pos = 0
        else:
            zp = z[d - 1]
            if zd > ENTRY_Z and zp <= ENTRY_Z:
                pos = -1
            elif zd < -ENTRY_Z and zp >= -ENTRY_Z:
                pos = 1
        states[d] = pos
    return states


class Strategy(BaseStrategy):
    universe = ["SP500"]
    rebalance = "D"
    lookback = 400

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float | None] | None:
        f = _formation_position(prices.index)
        if f is None:
            return {}
        pairs = _select_pairs(prices.iloc[f - WINDOW + 1 : f + 1])
        trade = prices.iloc[f:]

        target: dict[str, float] = {}
        previous: dict[str, float] = {}
        for a, b, beta, mu, sd in pairs:
            if a not in trade.columns or b not in trade.columns:
                continue
            la = np.log(trade[a].to_numpy(dtype=float))
            lb = np.log(trade[b].to_numpy(dtype=float))
            z = (la - beta * lb - mu) / sd
            states = _pair_states(z)
            cur = int(states[-1])
            prev = int(states[-2]) if len(states) >= 2 else 0
            for book, pos in ((target, cur), (previous, prev)):
                if pos != 0:
                    book[a] = book.get(a, 0.0) + pos * LEG
                    book[b] = book.get(b, 0.0) - pos * LEG

        out: dict[str, float | None] = {}
        columns = set(str(c) for c in prices.columns)
        for tk in sorted(set(target) | set(ctx.holdings)):
            if tk not in columns:
                continue
            tgt = round(target.get(tk, 0.0), 10)
            held = float(ctx.holdings.get(tk, 0.0))
            if tgt == 0.0:
                if held != 0.0:
                    out[tk] = 0.0
                continue
            prev = round(previous.get(tk, 0.0), 10)
            if held != 0.0 and prev == tgt and np.sign(held) == np.sign(tgt):
                out[tk] = None
            else:
                out[tk] = float(tgt)

        if out and all(v is None for v in out.values()):
            return None
        return out
