# Candle Acceleration: Volume-Weighted Candle Impulse on 15-Minute Bars (`candle-acceleration-30m-khoong-2026`)

- Outcome: **published** on 2027-01-01 (AI-generated, unverified)
- Paper: Novel Physics-Inspired Trading Signals from OHLCV Data: Acceleration, Relative Rebound, Critical Slowing, Consensus, and Volume Propulsion (Wei Hao Khoong, 2026). https://arxiv.org/abs/2612.08094
- Found by: arxiv (`arxiv:2612.08094#candle-acceleration`); text used: full text (https://arxiv.org/html/2612.08094), read in memory, references and proofs removed (3,551 characters)
- One of several strategies in this paper: Candle Acceleration: One-bar intraday rule on stocks. Be long while the ratio of the previous bar's volume-weighted candle body to the absolute value of the bar before it is at least K (baseline 1) and positive, and the current bar closed up. Exit on any valid bar that fails these conditions.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper defines Candle Acceleration and its walk-forward retuning in enough detail to compute from 15-minute bars with volume on the authors' own US stocks. The two young leveraged ETFs are left out, and the retuning cadence is fixed at the paper's stated default.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 5.5, Assets, benchmark, and options mode); our own choice: Equal one-sixth slices and dropping NVDL and TSLL.
- Rule 2: found in the paper (Section 6.1, Sample and evaluation protocol); our own choice: Choosing the 15-minute interval, and filling one minute after the decision.
- Rule 3: found in the paper (Section 4.1, Candle Acceleration)
- Rule 4: found in the paper (Section 4.1, Candle Acceleration)
- Rule 5: found in the paper (Section 4.1, Candle Acceleration)
- Rule 6: found in the paper (Section 5.6, Costs, sizing, and risk controls); our own choice: Priority of the stop over the signal on the same bar.
- Rule 7: found in the paper (Section 5.3, Multi-pass walk-forward retuning); our own choice: Converting the 10% default fraction to 25 sessions and capping the prefix at about 700 sessions.
- Rule 8: found in the paper (Section 5.1, Candidate grids); our own choice: Exhaustive search in place of TPE trials, and the tie-break.

## What a second reading of the paper found
Sent back for correction before the code was written.

- Rules fix K=1, full size and a 10% stop. The paper's reported results retune all three walk-forward on an expanding training prefix to maximise total return, which is computable from price bars. Retune per stock over the paper's K, size (0.5–1.0) and stop (5–25%) grids, capping history as the engine requires. (the paper: "The runs used Optuna TPE with 50 trials per fold and seed 42, maximizing total return.")
- NVDL and TSLL are dropped, leaving six stocks at one sixth each. The paper trades eight tickers, and both ETFs are available. This is not forced: include all eight at one eighth each, keeping NVDL and TSLL flat until their data begin, without delaying the backtest. (the paper: "eight tickers (AAPL, AMZN, META, NFLX, NVDA, NVDL, TSLA, and TSLL)")

## Notes from extraction to coding
Decision times are "09:45" through "15:45" every 15 minutes, plus "close". Use only completed bars, and on early-close days use the bars that exist. The signal needs three bars: t (for the close comparison with t-1), t-1 and t-2 (for Q). Retune at the first decision of the first session and of every 25th session after it, and cache the selected (K, w, L) per stock between retunes. The training window excludes the retune session. The tuning must be fast: a(t) and the up-close flag can be computed once, and only 14 x 5 = 70 position paths per stock are needed (K x L), because w only scales the trade returns. Vectorise, or jump from entry to the first exit bar by index instead of looping over every bar. In the training simulation, a signal or stop at bar t fills at the open of bar t+1. Remember each live position's w and L at entry. Return 'no change' when no stock changes between long and flat; when any does, return w/6 (each stock's own entry w) for every long stock and 0 for the others. Take the entry price for the stop from the engine's recorded entry price. At the first decision all stocks are flat.

## Validation
- Code attempts: 2 (passed on the first try: no)
- Attempt 1 failed: data_coverage: lookback 18900 15Min bars needs 5858 more bars before 2016-01-04 (intraday data starts 2016-01-04)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review candle-acceleration-30m-khoong-2026 --match yes` (or `--match no --note "..."`)
