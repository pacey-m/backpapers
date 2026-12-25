# Algorithmic Chart Patterns on Individual Stocks (`chart-patterns-lo-2000`)

- Outcome: **published** on 2026-12-25 (AI-generated, unverified)
- Paper: Foundations of Technical Analysis: Computational Algorithms, Statistical Inference, and Empirical Implementation (Andrew W. Lo, Harry Mamaysky, Jiang Wang, 2000). https://doi.org/10.3386/w7613
- Found by: openalex (`doi:10.3386/w7613`); text used: abstract only (open-access PDF: HTTP 403 for https://doi.org/10.3386/w7613)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The chart patterns are defined purely on daily closing prices through kernel smoothing and local extrema, so they can be computed on point-in-time S&P 500 members. The directional long-short portfolio and several pattern details are our assumptions, because only the abstract was available.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Vectorise: precompute, for each grid h_cv, the 38x38 leave-one-out weight matrix (zero diagonal, rows normalised) and the 38x38 full smoother with h = 0.3*h_cv (rows normalised). Apply them to the 38 x N price matrix for all stocks at once. Small h gives tiny weights: compute exponents relative to the largest one in each row (subtract the row's maximum log weight) to avoid division by zero. Ties in the CV error go to the smallest h_cv. Ties when picking the raw max or min in s-1..s+1 go to day s first, then the earlier day. 'Within x% of their average' means |Ei - mean| / mean <= x. Extrema should alternate between maxima and minima. 'Day 35' refers to the smoothed extremum's day s, not the raw close's day. For double patterns, E1 is any earlier maximum (minimum) whose highest (lowest) later maximum (minimum) is the one from day 35; the day separation uses the raw pattern-point days. The function has no memory: return the full weight vector every session, all zeros when there is no signal.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review chart-patterns-lo-2000 --match yes` (or `--match no --note "..."`)
