# Oscillator Well: Volatility-Scaled Dip Rebound on 15-Minute Bars (`oscillator-well-dip-rebound-khoong-2026`)

- Outcome: **failed** on 2027-01-02 (AI-generated, unverified)
- Paper: Novel Physics-Inspired Trading Signals from OHLCV Data: Acceleration, Relative Rebound, Critical Slowing, Consensus, and Volume Propulsion (Wei Hao Khoong, 2026). https://arxiv.org/abs/2612.08094
- Found by: arxiv (`arxiv:2612.08094#oscillator-well-normalized-dip-rebound`); text used: full text (https://arxiv.org/html/2612.08094), read in memory, references and proofs removed (3,551 characters)
- One of several strategies in this paper: Oscillator Well (normalized dip rebound): Long-only intraday mean-reversion on single stocks. Buy when the volatility-scaled distance of log price below its N-bar mean (z_t) is at or below -z_in, z is rising, and the bar closed up. Exit when z recovers to at least -z_out, on a flat or down bar, or after 3N bars (baseline N=40, z_in=1.5, z_out=0.25).
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper defines Oscillator Well in full, together with the walk-forward retuning behind its reported results, on eight US tickers that intraday data can reproduce. The retuning is now part of the rules; what remains different is the search method, a fixed retuning cadence and a single bar interval.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 6.1, Sample and evaluation protocol); our own choice: Equal 1/8 slices of one portfolio (the paper runs each ticker as its own account).
- Rule 2: found in the paper (Section 3.1, Bars and information timing); our own choice: The 15-minute interval among the four tested; regular hours only; fill one minute after the decision.
- Rule 3: found in the paper (Section 4.3, Oscillator Well); our own choice: Sample (not population) standard deviation.
- Rule 4: found in the paper (Section 4.3, Oscillator Well)
- Rule 5: found in the paper (Section 3.2, Signal state and direction)
- Rule 6: found in the paper (Section 3.2, Signal state and direction); our own choice: Counting the bars from the entry fill.
- Rule 7: found in the paper (Section 5.6, Costs, sizing, and risk controls)
- Rule 8: found in the paper (Section 5.3, Multi-pass walk-forward retuning); our own choice: Fixing the cadence at the default 0.10 and turning it into 36 calendar days counted from the first bar.
- Rule 9: found in the paper (Section 5.1, Candidate grids); our own choice: Using the exhaustive search rather than the sampled search of the reported runs.
- Rule 10: found in the paper (Section 5.4, Objectives and reported metrics); our own choice: The tie-break, ignoring whole-share rounding and valuing an open position at the last close.
- Rule 11: found in the paper (Section 5.3, Multi-pass walk-forward retuning); our own choice: Keeping the position fraction until the sale and applying the new N and z_out to open positions.

## What a second reading of the paper found
Sent back for correction before the code was written.

- The rules drop NVDL and TSLL and use six 1/6 slices; the paper trades eight tickers. Both funds have prices from 2022, so starting around 2023 still leaves over 3 years of backtest. The exclusion isn't forced. Trade all eight, each with a 1/8 slice. (the paper: "eight tickers (AAPL, AMZN, META, NFLX, NVDA, NVDL, TSLA, and TSLL)")

## Notes from extraction to coding
Keep the full 15-minute history per ticker (expanding window). Decision times: 09:45, 10:00, ..., 15:45 and close; on early-close days skip the times after the close. Use only completed bars. Compute mu and sigma with windows ending at t-1 (shift by one); z_(t-1) is the previous value of the z series. Each ticker has its own block calendar, anchored on the date of its first bar, so block k covers days [first + 36k, first + 36(k+1)). The parameters for block k depend only on bars before the block starts, so cache them by (ticker, k). For speed, compute z once per N; entry candidates are a vectorised mask per (N, z_in), and each trade's exit is usually found within a few bars, so loop only over entries. w does not change trade timing, so simulate each (N, z_in, z_out, s) once and compound for the six values of w. Grid order for ties: N ascending, z_in ascending, z_out ascending, w ascending, s ascending. In training, ignore an entry signal on the last training bar (no fill available). Count holding bars from the first bar completed after the entry fill. If a ticker exits at a decision, do not re-enter at that same decision (our choice). An undefined z does not by itself close a position. If a ticker has no bar at a decision time, leave its position unchanged. Return 'no change' when no ticker changes state, so that weights are not rebalanced needlessly. A candidate with no trades has a total return of 0 and can win if all others lose; that is intended.

## Validation
- Code attempts: 1 (passed on the first try: no)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review oscillator-well-dip-rebound-khoong-2026 --match yes` (or `--match no --note "..."`)
