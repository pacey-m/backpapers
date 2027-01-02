# Bias-Corrected Feature Selection for Next-Day FX Direction (`bfsa-fx-jukl-2026`)

- Outcome: **published** on 2027-01-02 (AI-generated, unverified)
- Paper: Bias-Corrected Feature Selection for Short-Horizon FX Trading: Evidence from Liquid Currency Pairs (David Jukl, Jan Lánský, 2026). https://doi.org/10.3390/metrics3010006
- Found by: openalex (`doi:10.3390/metrics3010006`); text used: full text (https://www.mdpi.com/3042-5042/3/1/6/pdf), read in memory, references and proofs removed (7,303 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper states and tests a daily long/short rule on 14 G10 currency pairs using close-based features, all of which our data cover. Its main version (BFSA-Fixed) leaves the predictive learner and several search settings open and defines the selection objective inconsistently, so the copy is a loose one.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: 1.35, annual return: None, annual vol: None
- Where: Table 2, row BFSA-Fixed, column Mean Sharpe (horizon 1, net of costs): average of the 14 single-pair Sharpe ratios, not the Sharpe of the combined portfolio, which the text only describes as above 2.

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 5.1, Figure 3 discussion; pair list in Section 4.1); our own choice: Weight of 1/14 per pair and daily rebalancing of the equal weights.
- Rule 2: found in the paper (Section 4.2 and Appendix A, Table A1); our own choice: Bollinger multiplier of 2, Wilder RSI, two separate EMA candidates, handling of edge cases, omission of F29, F30 and F32.
- Rule 3: found in the paper (Section 3.1.1)
- Rule 4: found in the paper (Section 4.3, window specification and Table 1); our own choice: Anchoring of the refit schedule at the first eligible day.
- Rule 5: found in the paper (Section 4.2); our own choice: Zero-variance features are set to 0.
- Rule 6: found in the paper (Section 3.3.1); our own choice: Using logistic regression for BFSA-Fixed, with an L2 penalty of C = 1.
- Rule 7: found in the paper (Section 3.4.1); our own choice: No neutral band.
- Rule 8: found in the paper (Section 3.2.5); our own choice: Flat 2 bp cost in the score and zero starting position.
- Rule 9: found in the paper (Section 3.2.3); our own choice: Random start, swap move, starting temperature 1.0, cooling rate 0.95, one restart.
- Rule 10: found in the paper (Section 3.2.7); our own choice: Per-pair choice at the first refit, three fine grid points, Brier-type MSE, tie rule.
- Rule 11: found in the paper (Section 4.3, step (4))

## Notes from extraction to coding
Request all history available (expanding), so that the refit schedule, the recursive EMA and RSI values and the one-time lambda choice stay the same between calls. Refit days are counted by position in the price index from the first eligible day. Cache the lambda for each pair and the fitted model for each (pair, refit index); results must be identical if recomputed from scratch, so seed the random generator deterministically from the pair's index, the refit index, and for the lambda search the fold and lambda position (do not use Python's hash()). Rows used for fitting at refit day d must have labels known by d, so the last row is d-1. Within the lambda search, T is the four non-held-out blocks (it may lie after the held-out block; all of it is before the refit day), and standardisation uses that T. For the position-change cost in V, treat the block's days as consecutive. Logistic regression: Newton/IRLS minimising 0.5*||w||^2 + sum of log-loss (the C = 1 convention), at most about 25 iterations with a tolerance near 1e-6. If all labels in a fit sample are the same, predict that class frequency. Precompute the feature matrix once per pair, since there are many fits (100 per pair per refit). Before the first eligible refit, hold zero weights. Candidate set size is 30 (F1-F17, F18a, F18b, F19-F28, F31). Median for F31 is over the 252 values of the 20-day std ending at t.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review bfsa-fx-jukl-2026 --match yes` (or `--match no --note "..."`)
