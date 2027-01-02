# Candle Acceleration: Volume-Weighted Candle Impulse on 15-Minute Bars (`candle-acceleration-30m-khoong-2026`)

- Outcome: **failed** on 2027-01-02 (AI-generated, unverified)
- Paper: Novel Physics-Inspired Trading Signals from OHLCV Data: Acceleration, Relative Rebound, Critical Slowing, Consensus, and Volume Propulsion (Wei Hao Khoong, 2026). https://arxiv.org/abs/2612.08094
- Found by: arxiv (`arxiv:2612.08094#candle-acceleration`); text used: full text (https://arxiv.org/html/2612.08094), read in memory, references and proofs removed (3,551 characters)
- One of several strategies in this paper: Candle Acceleration: One-bar intraday rule on stocks. Be long while the ratio of the previous bar's volume-weighted candle body to the absolute value of the bar before it is at least K (baseline 1) and positive, and the current bar closed up. Exit on any valid bar that fails these conditions.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper states Candle Acceleration in full, including the walk-forward retuning of its threshold, position size and stop, and tests it on US equities using only OHLCV bars, which our intraday data cover. We trade six of its eight tickers, because the two young leveraged funds would move the backtest start from 2018 to 2023.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 5.5, Assets, benchmark, and options mode); our own choice: Equal 1/6 slices combining the stocks; dropping NVDL and TSLL.
- Rule 2: found in the paper (Section 6.1, Sample and evaluation protocol); our own choice: Choosing the 15-minute interval and regular trading hours.
- Rule 3: found in the paper (Section 4.1, Candle Acceleration)
- Rule 4: found in the paper (Section 4.1, Candle Acceleration)
- Rule 5: found in the paper (Section 4.1, Candle Acceleration)
- Rule 6: found in the paper (Section 5.3, Multi-pass walk-forward retuning); our own choice: Keeping the entry position fraction too, and allowing re-entry after a stop.
- Rule 7: found in the paper (Section 5.3, Multi-pass walk-forward retuning); our own choice: Fixing the cadence at 36 calendar days and anchoring it at the first available bar.
- Rule 8: found in the paper (Section 5.1, Candidate grids); our own choice: Tie-breaking order; full grid instead of the 50 TPE trials of the reported runs.

## What a second reading of the paper found
Sent back for correction before the code was written.

- Rules fix K=1, full position and a 10% stop. The paper's reported results retune all three per ticker, walk-forward. Do the same on past bars only: expanding window, its grids (K 0–4, fraction 0.5–1.0, stop 5–25%), maximising total return, retuned at the default 10%-of-sample cadence (about five weeks). This is computable from prices. (the paper: "each retuning cycle selects all signal and risk parameters using only the training")
- NVDL and TSLL are dropped, leaving six stocks with 1/6 slices. The paper trades eight tickers including both. Nothing forces this: trade all eight with 1/8 slices, each leveraged fund's slice staying in cash until it is listed (2022), so the backtest start need not move. (the paper: "eight tickers (AAPL, AMZN, META, NFLX, NVDA, NVDL, TSLA, and TSLL)")

## Notes from extraction to coding
State, parameters and tuning are all per stock.

Bars: form 15-minute bars from 09:30. The last bar of a normal day is 15:45-16:00 and is decided at 'close'. On early-close days use only the bars that exist and make sure the final bar of that day is still processed once. t-1, t-2 and close(t-1) are the previous bars in the continuous sequence, across day boundaries.

Signal edge cases: if Q(t-1) = 0 and Q(t-2) != 0, a = 0 is defined and means exit (also when K = 0, because a > 0 is required). If the feature is undefined, keep the current state, even on a down bar; only the stop can close the position.

Tuning speed: w does not change trade timing, so there are only 14 x 5 = 70 distinct trade paths (K, s). Keep the closed-trade returns, or the running sum of log(1 + w x r) for the six w values, for each path. Because the training window only expands, the paths can be extended incrementally from one retuning to the next and vectorised over the 70 paths. Any cache must give exactly the same result as recomputing from the first bar.

In the tuning simulation the position starts flat at the first bar, a signal or stop at bar t fills at the open of bar t+1, and no re-entry happens on the same bar that triggers a stop. A command on the last training bar that cannot fill inside the window is ignored.

Retuning: at the first decision on or after each boundary (first bar date + 36k days), use only bars dated before the boundary. An open position keeps its entry w and s, while the new K applies to its later signals.

Orders: the live stop compares the latest bar close with the engine's entry price for that stock. Return 'no change' when no stock's state changes. When one stock changes, keep the others at their entry target weights.

If volumes are not split-adjusted, the ratio is briefly distorted around a split; no special handling is needed.

## Validation
- Code attempts: 1 (passed on the first try: no)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review candle-acceleration-30m-khoong-2026 --match yes` (or `--match no --note "..."`)
