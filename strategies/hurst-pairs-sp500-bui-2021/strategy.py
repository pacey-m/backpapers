"""Hurst exponent pair trading on S&P 500 stocks.

Paper: Bui, Q. and Slepaczuk, R. (2021), "Applying Hurst Exponent in pair
trading strategies on Nasdaq 100 index", Physica A: Statistical Mechanics and
its Applications. doi:10.1016/j.physa.2021.126784

Rules (meta.json "rules"):
1. Universe: the S&P 500 members on each decision date. Run daily (D). Pairs are
   re-formed on the first session of each calendar month; positions in pairs
   dropped from the list are closed.
2. Formation window: the last 252 sessions of adjusted closes. Use only stocks
   with complete data over the window.
3. Candidate pairs: compute the correlation of daily returns over the window for
   all stock pairs. Keep the 300 most correlated pairs.
4. For each candidate pair, regress log price of A on log price of B over the
   window (OLS with intercept) to get the hedge ratio beta. The spread is
   logA - beta*logB.
5. Hurst exponent: estimate the generalised Hurst exponent H(q=1) of the spread.
   Use tau from 1 to 19 and the mean absolute increment
   K(tau)=mean|S(t+tau)-S(t)|. H is the slope of log K(tau) against log tau.
   Select the 10 pairs with the lowest H, requiring H < 0.5 and no stock used
   twice. Skip any pair whose H is not below 0.5.
6. Signal: for each selected pair, the z-score is the spread's current value
   minus its formation-window mean, divided by its formation-window standard
   deviation. Beta and the mean and standard deviation stay fixed until the next
   monthly formation.
7. Entry: if z > 2, short the spread (short A, long beta*B). If z < -2, long the
   spread (long A, short beta*B). Exit when |z| < 0.5, when the pair is dropped
   at the monthly re-formation, or when the pair has been held for 60 sessions.
8. Sizing: each pair gets 10% of NAV gross when open. The A leg is +-5% and the
   B leg is the opposite sign with |weight| = 5% * beta / (1+beta), normalised so
   that the two legs' gross sum is 10% of NAV. Beta is floored at 0.2 and capped
   at 5. Gross exposure is at most 100%, and cash is idle otherwise.
9. Return 'no change' to the engine on days with no entry or exit signal.

Implementation notes
* Stateless formation: on every call the pair list is recomputed from the
  252-session window ending at the first session of the current month found in
  ``prices`` (so beta, mean and std are those of the monthly formation and stay
  fixed within the month). It uses today's index members, so a stock that joined
  the index mid-month (with full history) can enter the computation; this is a
  small deviation from forming strictly on the first session's member list. The
  forced first decision (not a month start) uses its month's first session.
* Stocks are sorted by ticker; in a pair, A is the ticker that sorts first.
  Correlation ties and Hurst ties are broken by that order (stable sorts).
* Sizing reading of rule 8: the legs are in ratio 1 : beta and normalised to 10%
  gross, i.e. |w_A| = 10%/(1+beta), |w_B| = 10%*beta/(1+beta), with beta clipped
  to [0.2, 5] for sizing only (the spread and z-score use the OLS beta).
* A pair is "open" when both its stocks are held with opposite signs. Any held
  stock that is not part of an open selected pair is closed (pair dropped at
  re-formation, or a broken pair). The 60-session limit counts sessions since
  the A leg was entered (ctx.sessions_held). After a time exit the pair may
  re-enter on a later day if |z| is still above 2 (the rules do not forbid it).
* An open pair is not flipped if z crosses to the opposite extreme; it only
  exits on the listed conditions. Signals use daily closes only.
* Standard deviation uses ddof=1. Open positions are kept with ``None`` (they
  drift, no rebalancing); if no entry or exit fires, ``None`` is returned.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

FORM = 252
N_CAND = 300
N_PAIRS = 10
H_MAX = 0.5
TAUS = np.arange(1, 20)
Z_ENTRY = 2.0
Z_EXIT = 0.5
MAX_HOLD = 60
PAIR_GROSS = 0.10
BETA_MIN = 0.2
BETA_MAX = 5.0


class Strategy(BaseStrategy):
    universe = ["SP500"]
    rebalance = "D"
    lookback = 280

    def _formation(self, prices: pd.DataFrame) -> list[tuple[str, str, float, float, float]]:
        idx = prices.index
        month_key = np.asarray(idx.year * 12 + idx.month)
        first = int(np.argmax(month_key == month_key[-1]))
        form = prices.iloc[: first + 1].iloc[-FORM:]
        if len(form) < FORM:
            return []
        complete = form.notna().all() & (form > 0).all()
        cols = sorted(c for c in form.columns if bool(complete[c]))
        form = form.loc[:, cols]
        rets = form.pct_change().iloc[1:].to_numpy(dtype=float)
        ok = rets.std(axis=0) > 0
        cols = [c for c, k in zip(cols, ok) if k]
        if len(cols) < 2:
            return []
        rets = rets[:, ok]
        logp = np.log(form.loc[:, cols].to_numpy(dtype=float))

        corr = np.corrcoef(rets, rowvar=False)
        iu, ju = np.triu_indices(len(cols), k=1)
        vals = np.nan_to_num(corr[iu, ju], nan=-np.inf)
        order = np.argsort(-vals, kind="stable")[:N_CAND]
        ia, ib = iu[order], ju[order]

        y = logp[:, ia]
        x = logp[:, ib]
        xc = x - x.mean(axis=0)
        yc = y - y.mean(axis=0)
        with np.errstate(divide="ignore", invalid="ignore"):
            beta = (xc * yc).sum(axis=0) / (xc ** 2).sum(axis=0)
            spread = y - beta * x
            log_k = np.vstack(
                [np.log(np.abs(spread[t:] - spread[:-t]).mean(axis=0)) for t in TAUS]
            )
            lt = np.log(TAUS.astype(float))
            ltc = lt - lt.mean()
            hurst = (ltc[:, None] * (log_k - log_k.mean(axis=0))).sum(axis=0) / (ltc ** 2).sum()
        mu = spread.mean(axis=0)
        sd = spread.std(axis=0, ddof=1)

        valid = np.isfinite(hurst) & np.isfinite(beta) & np.isfinite(mu) & np.isfinite(sd) & (sd > 0)
        h_sort = np.where(valid, hurst, np.inf)
        selected: list[tuple[str, str, float, float, float]] = []
        used: set[str] = set()
        for k in np.argsort(h_sort, kind="stable"):
            if not valid[k] or hurst[k] >= H_MAX or len(selected) >= N_PAIRS:
                break
            a, b = cols[ia[k]], cols[ib[k]]
            if a in used or b in used:
                continue
            used.update((a, b))
            selected.append((a, b, float(beta[k]), float(mu[k]), float(sd[k])))
        return selected

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float | None] | None:
        pairs = self._formation(prices)
        last = prices.iloc[-1]
        columns = set(prices.columns)
        held = {t: w for t, w in ctx.holdings.items() if t in columns and w != 0}

        changes: dict[str, float] = {}
        keep: set[str] = set()
        for a, b, beta, mu, sd in pairs:
            pa, pb = last.get(a), last.get(b)
            if pa is None or pb is None or not (pa > 0 and pb > 0):
                continue
            z = (np.log(float(pa)) - beta * np.log(float(pb)) - mu) / sd
            if not np.isfinite(z):
                continue
            is_open = a in held and b in held and np.sign(held[a]) == -np.sign(held[b])
            if is_open:
                if abs(z) < Z_EXIT or ctx.sessions_held(a, prices) >= MAX_HOLD:
                    changes[a] = 0.0
                    changes[b] = 0.0
                else:
                    keep.update((a, b))
                continue
            if abs(z) > Z_ENTRY:
                bs = min(max(beta, BETA_MIN), BETA_MAX)
                wa = PAIR_GROSS / (1.0 + bs)
                wb = PAIR_GROSS * bs / (1.0 + bs)
                side = -1.0 if z > 0 else 1.0
                changes[a] = float(side * wa)
                changes[b] = float(-side * wb)

        for t in held:
            if t not in keep and t not in changes:
                changes[t] = 0.0

        if not changes:
            return None
        out: dict[str, float | None] = {t: None for t in held}
        out.update(changes)
        return out
