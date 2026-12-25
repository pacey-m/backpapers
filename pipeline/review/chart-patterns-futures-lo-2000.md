# Kernel-Smoothed Chart Patterns on Futures (`chart-patterns-futures-lo-2000`)

- Outcome: **published** on 2026-12-25 (AI-generated, unverified)
- Paper: Foundations of Technical Analysis: Computational Algorithms, Statistical Inference, and Empirical Implementation (Andrew W. Lo, Harry Mamaysky, Jiang Wang, 2000). https://doi.org/10.3386/w7613
- Found by: openalex (`doi:10.3386/w7613#chart-patterns-on-futures`); text used: abstract only (open-access PDF: HTTP 403 for https://doi.org/10.3386/w7613)
- One of several strategies in this paper: Chart patterns on futures: The same kernel-smoothed chart patterns, long after bullish and short after bearish ones, on futures across asset classes (ES=F, NQ=F, ZN=F, ZB=F, CL=F, NG=F, GC=F, HG=F, ZC=F, ZS=F, ZW=F, LE=F, 6E=F, 6J=F, 6B=F, 6A=F), checked daily with a holding period of several sessions.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper's kernel-smoothed chart patterns need only daily closes, so they can be applied to futures across asset classes. This is a different market from a stock-based test of the same paper, so its returns should differ.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
The strategy can be stateless: on each decision date, recompute the signal for each of the last 5 sessions from the history, each with its own 38-close window, and take the latest non-zero one. Volatility uses returns up to that signal's date. To decide on 'no change', compute the targets for the previous session the same way and compare them. Caching signals by (ticker, date) is fine but must not change results. Kernel weight matrices for the grid and for 0.3*h can be precomputed once, since the day numbers are always 0..37; leave-one-out sets the diagonal to zero. At very small h the self-weight dominates and the smoothed series is almost the raw one, which is expected. Use the NYSE-session history given, and compute returns from consecutive closes. If a return is not finite or a price is non-positive (crude oil in April 2020), treat the windows that contain it as having no signal. 'Within x% of their average' means abs(E - mean) <= x * mean. All inequalities between extrema are strict.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review chart-patterns-futures-lo-2000 --match yes` (or `--match no --note "..."`)
