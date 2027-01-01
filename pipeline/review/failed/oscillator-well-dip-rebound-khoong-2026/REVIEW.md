# Oscillator Well: Volatility-Scaled Dip Rebound on 15-Minute Bars (`oscillator-well-dip-rebound-khoong-2026`)

- Outcome: **failed** on 2027-01-01 (AI-generated, unverified)
- Paper: Novel Physics-Inspired Trading Signals from OHLCV Data: Acceleration, Relative Rebound, Critical Slowing, Consensus, and Volume Propulsion (Wei Hao Khoong, 2026). https://arxiv.org/abs/2612.08094
- Found by: arxiv (`arxiv:2612.08094#oscillator-well-normalized-dip-rebound`); text used: full text (https://arxiv.org/html/2612.08094), read in memory, references and proofs removed (3,551 characters)
- One of several strategies in this paper: Oscillator Well (normalized dip rebound): Long-only intraday mean-reversion on single stocks. Buy when the volatility-scaled distance of log price below its N-bar mean (z_t) is at or below -z_in, z is rising, and the bar closed up. Exit when z recovers to at least -z_out, on a flat or down bar, or after 3N bars (baseline N=40, z_in=1.5, z_out=0.25).
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper defines Oscillator Well in full, with baseline signal and risk settings, long-only on eight US-listed stocks and ETFs from price bars, and includes it in its walk-forward results. It needs only intraday closes, which the engine has; the fold-by-fold retuning is replaced by the authors' baseline settings.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 6.1 (tickers); Section 5.5 (independent evaluation)); our own choice: Equal one-eighth slices combined in one portfolio; cash while an instrument lacks history.
- Rule 2: found in the paper (Section 3.1); our own choice: Choice of the 15-minute interval among the four tested.
- Rule 3: found in the paper (Section 4.3); our own choice: Sample (not population) standard deviation.
- Rule 4: found in the paper (Section 4.3)
- Rule 5: found in the paper (Section 3.1)
- Rule 6: found in the paper (Section 3.2)
- Rule 7: found in the paper (Section 5.6)
- Rule 8: found in the paper (Section 3.2); our own choice: No re-entry on the bar that triggers an exit.

## What a second reading of the paper found
Sent back for correction before the code was written.

- The rules trade six tickers, dropping NVDL and TSLL, although the paper's universe has eight. Both are US-listed ETFs with available prices, so nothing forces this. Trade all eight, each with a one-eighth slice that stays in cash until the fund has enough history. (the paper: "eight tickers (AAPL, AMZN, META, NFLX, NVDA, NVDL, TSLA, and TSLL)")

## Notes from extraction to coding
Decision times are every 15 minutes from 09:45 to 15:45 plus "close". On early-close days use only the bars that exist. At least N+2 bar closes are needed (N+1 returns for z_(t-1)). The returns series includes the overnight change in the first bar of each day. Count holding time in 15-minute bars since the entry decision: sell at the decision where 120 bars have elapsed. Take the entry price from the engine's position entry price. Return "no change" when no instrument changes state. Otherwise set 1/8 for each held instrument and 0 for the others. A missing or NaN close gives no new entry and leaves that position unchanged. NVDL and TSLL have no data before 2022; handle leading NaNs without failing and keep their slices in cash.

## Validation
- Code attempts: 2 (passed on the first try: no)
- Attempt 1 failed: data_coverage: NVDL: no intraday prices at 2017-12-20 15:15, inside the first decision's lookback; TSLL: no intraday prices at 2017-12-20 15:15, inside the first decision's lookback; NVDL: no trades on 1249 session(s), first 2017-12-29; TSLL: no trades on 1159 session(s), first 2017-12-29

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review oscillator-well-dip-rebound-khoong-2026 --match yes` (or `--match no --note "..."`)
