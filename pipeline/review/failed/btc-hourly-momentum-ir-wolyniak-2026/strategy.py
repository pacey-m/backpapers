"""Hourly Bitcoin momentum with information-ratio threshold selection.

Paper: Wołyniak, J. and Ślepaczuk, R. (2026), "From Forecast Error to Trading
Outcomes: A Chronological Decision-Layer Evaluation of Frozen Models in Hourly
Bitcoin". arXiv:2612.03609

Rules (meta.json "rules"):
1. Use 60-minute BTC-USD bars on the 24/7 UTC calendar. Decide at the end of
   every hour (01:00 through 23:00 and 24:00 UTC); the order fills one minute
   later.
2. Signal at the decision after completed bar b: e_b = close of bar b / close of
   bar b-1 - 1, the last observed hourly return.
3. For a band tau, the exposure is +1 (long 100% of NAV) if e_b > tau, -1 (short
   100%) if e_b < -tau, and 0 if |e_b| <= tau. It is re-evaluated at every hourly
   decision, with no minimum holding period.
4. A decision is eligible only if the last 512 hourly bars up to and including
   bar b are consecutive calendar hours with none missing. Otherwise the
   exposure is 0. Apply the same eligibility to every past row of the candidate
   accounts.
5. The candidate bands tau are these 21 values in percent: 0.125, 0.25, 0.5,
   0.75, 1, 1.5, 2, 2.5, 3, 4, 5, 7, 10, 12.5, 15, 17.5, 20, 22.5, 25, 27.5, 30.
6. For each band, build a hypothetical account. Its net return on row s is
   R_s = (1 - 0.001 * |p_s - p_(s-1)|) * (1 + p_s * r_s) - 1, where p_s is the
   band's exposure decided after bar s, r_s = Q_(s+1) / Q_s - 1, and Q_s is the
   open of the hourly bar that follows bar s (our choice of price proxy).
7. At the decision after bar b, the scoring window holds at most the 8,760 most
   recent rows whose return had ended before the decision. The newest row used
   is s = b-2, because the returns of rows b-1 and b end at or after the current
   execution time.
8. Score each band over the window's n rows:
   ARC = exp((8765.82 / n) * sum of log(1 + R_s)) - 1;
   ASD = sqrt(8765.82) * sample standard deviation of R_s (denominator n-1);
   score = ARC / ASD.
9. Cash scores 0. Choose the band with the highest finite positive score. Stay in
   cash if no band's score is above 0, if there are fewer than 24 rows, or if a
   band's volatility is zero or undefined (such a band cannot be chosen). If
   several bands tie for the highest positive score, take the largest band.
10. Set the BTC-USD target weight to the chosen band's exposure for the current
    signal e_b (+1, -1 or 0), or to 0 if cash is chosen. Uninvested capital stays
    in cash. The rule is expected to be flat almost all of the time (the paper
    reports a position on about 0.09% of hours).

Implementation notes
* Bars are indexed by their END time, so bar b is the last row of ``prices``.
  If the bar ending at the decision time is missing (the last row is an hour or
  more old), the decision is treated as ineligible and the target is 0.
* Rows of the hypothetical accounts are the available bars. Q_s is the open of
  the next available bar, so a return next to a missing hour spans the gap to
  the next available open, with the exposure carried across it.
* Eligibility: 512 available bars ending at s must span exactly 511 hours.
* Ineligible past rows have exposure 0 and still count as rows.
* p_(s-1) for the first row of the window is the preceding row's exposure; it is
  0 only when no preceding row exists.
* Before 8,760 rows are available, the rows that exist are used (at least 24).
* The 0.001 charge only enters the band scores. The engine charges its own costs.
* The target weight is returned explicitly at every decision, including 0.
* If |e_b| is no larger than the smallest band, every band is flat, so the
  scores are not computed.
* lookback = 9360 bars (390 days): 8,760 scoring rows, the 512-bar eligibility
  context and some spare bars.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

TICKER = "BTC-USD"
TAUS = np.array(
    [0.125, 0.25, 0.5, 0.75, 1.0, 1.5, 2.0, 2.5, 3.0, 4.0, 5.0,
     7.0, 10.0, 12.5, 15.0, 17.5, 20.0, 22.5, 25.0, 27.5, 30.0]
) / 100.0
CONTEXT_BARS = 512
SCORE_ROWS = 8760
MIN_ROWS = 24
HOURS_PER_YEAR = 8765.82
SCORING_COST = 0.001


class Strategy(BaseStrategy):
    universe = ["BTC-USD"]
    rebalance = "I"
    lookback = 9360
    decision_times = [f"{hour:02d}:00" for hour in range(1, 24)] + ["close"]
    bar = "60Min"
    fields = ["close", "open"]

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        flat = {TICKER: 0.0}
        close = prices["close"][TICKER].to_numpy(dtype=float)
        open_ = prices["open"][TICKER].to_numpy(dtype=float)
        present = np.isfinite(close) & np.isfinite(open_)
        close, open_, times = close[present], open_[present], prices.index[present]
        n_bars = len(close)
        if n_bars < CONTEXT_BARS:
            return flat
        if ctx.time is not None and ctx.time - times[-1] >= pd.Timedelta(hours=1):
            return flat

        # Hour number of each bar, to find missing hours.
        hours = np.rint(
            np.asarray((times - times[0]) / pd.Timedelta(hours=1), dtype=float)
        ).astype(np.int64)
        span = CONTEXT_BARS - 1
        eligible = np.zeros(n_bars, dtype=bool)
        eligible[span:] = (hours[span:] - hours[:-span]) == span

        # Signal e_s, set to 0 on ineligible rows so that every band is flat there.
        signal = np.zeros(n_bars)
        signal[1:] = close[1:] / close[:-1] - 1.0
        signal = np.where(eligible, signal, 0.0)
        current = float(signal[-1])
        if abs(current) <= TAUS[0]:
            return flat

        # Scoring rows are start .. end-1; the newest is b-2.
        end = n_bars - 2
        start = max(0, end - SCORE_ROWS)
        count = end - start
        if count < MIN_ROWS:
            return flat

        first = max(0, start - 1)
        past = signal[first:end][:, None]
        exposure = np.sign(past) * (np.abs(past) > TAUS)
        if start == 0:
            previous = np.vstack([np.zeros((1, len(TAUS))), exposure[:-1]])
        else:
            previous = exposure[:-1]
            exposure = exposure[1:]

        # r_s = Q_(s+1) / Q_s - 1 with Q_s the open of the bar after s.
        returns = open_[start + 2:end + 2] / open_[start + 1:end + 1] - 1.0
        net = (
            (1.0 - SCORING_COST * np.abs(exposure - previous))
            * (1.0 + exposure * returns[:, None])
            - 1.0
        )

        arc = np.expm1((HOURS_PER_YEAR / count) * np.log1p(net).sum(axis=0))
        asd = np.sqrt(HOURS_PER_YEAR) * net.std(axis=0, ddof=1)
        score = np.full(len(TAUS), np.nan)
        traded = asd > 0.0
        score[traded] = arc[traded] / asd[traded]

        positive = np.isfinite(score) & (score > 0.0)
        if not positive.any():
            return flat
        best = score[positive].max()
        # TAUS ascends, so the last of any tied bands is the largest.
        chosen = np.flatnonzero(positive & (score == best))[-1]
        if abs(current) <= TAUS[chosen]:
            return flat
        return {TICKER: 1.0 if current > 0.0 else -1.0}
