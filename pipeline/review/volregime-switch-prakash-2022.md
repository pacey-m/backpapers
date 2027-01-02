# Volatility Regime Clustering: Switch Between SPY and Gold (`volregime-switch-prakash-2022`)

- Outcome: **published** on 2027-01-02 (AI-generated, unverified)
- Paper: Structural clustering of volatility regimes for dynamic trading strategies (Arjun Prakash, Nick James, Max Menzies, Gilad Francis, 2022). https://arxiv.org/abs/2004.09963
- Found by: arxiv (`arxiv:2004.09963`); text used: full text (https://arxiv.org/html/2004.09963), read in memory, references and proofs removed (10,835 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper states and tests a daily rule that switches between SPY and GLD according to which past volatility regime the latest returns resemble. It needs only daily closes of those two ETFs.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: 0.63, annual return: 0.094, annual vol: None
- Where: Section 4.1, validation metrics table for January 2008 - December 2020, 'Dynamic' row (SPY/GLD switching strategy): AR 0.094, SR 0.63. The SD column shows 0.010, which does not look annualised, so volatility is left empty.

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 4, opening paragraph)
- Rule 2: found in the paper (Section 4, sliding window paragraph)
- Rule 3: found in the paper (Section 2.1); our own choice: Correcting the standardisation to use the square root of the variance.
- Rule 4: found in the paper (Appendix A.3); our own choice: Constant threshold of 4.0 in place of the CPM package's thresholds; minimum applied to the split position.
- Rule 5: found in the paper (Section 2.2)
- Rule 6: found in the paper (Section 2.3); our own choice: Cap of K at m-1 and zero diagonal of the affinity matrix.
- Rule 7: found in the paper (Section 3.1, end); our own choice: Use of L_sym eigenvalues for the gap and the k-means initialisation.
- Rule 8: found in the paper (Section 4, sliding window paragraph); our own choice: Cluster variance measured on pooled returns.
- Rule 9: found in the paper (Section 4, sliding window paragraph); our own choice: Holding SPY when there is only one segment.
- Rule 10: found in the paper (Section 4, optimisation of n); our own choice: Next-session return timing and tie-break to the smallest n.
- Rule 11: found in the paper (Abstract); our own choice: Daily evaluation at the close.

## Notes from extraction to coding
Backtest start: the first decision is the first session of 2020. Declare the history or warm-up so the backtest starts there, rather than sitting in cash for 2018-2019. The code needs all history so far: for a decision in year y, block_start = 2008 + 4*floor((y-2008)/4), and the training window is calendar years block_start-4 to block_start-1. The first return of 2016 uses the last close of 2015. If the training window is not fully covered by the data, return zero weights.

Fitting: fit segments, clusters and n once per block and cache them by block_start. The fit must use only data from the training window. The one exception is that the n-return windows for the first days of the training window may reach back before it; if those earlier returns are missing, skip those days.

Change points: ranks use average ranks for ties. Restart index = segment start + m. After a restart, re-feed the already seen returns one at a time. Compute the statistic for all splits of a given N with a cumulative sum of the squared centred ranks.

Wasserstein distance between samples of different sizes: merge and sort both samples, then sum |F(x_k) - G(x_k)| * (x_(k+1) - x_k). Returns are not demeaned.

Clustering: use numpy.linalg.eigh. With m = 2, r = 2. For k-means use a deterministic farthest-point start (first centre is the row of the first segment, each next centre is the row farthest from the chosen ones) and Lloyd iterations until assignments stop changing. Drop empty clusters before ranking by variance. Guard against s_i = 0 with a tiny floor.

Matching: if two segments are equally close, take the earlier one.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review volregime-switch-prakash-2022 --match yes` (or `--match no --note "..."`)
