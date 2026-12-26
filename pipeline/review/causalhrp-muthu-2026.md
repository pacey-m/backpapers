# Market-Hedged Hierarchical Risk Parity with a Sparse Dependence Network (`causalhrp-muthu-2026`)

- Outcome: **published** on 2026-12-26 (AI-generated, unverified)
- Paper: Portfolio Optimisation with Causal Networks (Joshua Muthu, 2026). https://arxiv.org/abs/2611.39911
- Found by: arxiv (`arxiv:2611.39911`); text used: arXiv HTML (https://arxiv.org/html/2611.39911), references and proofs removed (8,357 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper is a long-only hierarchical risk allocator, and its own graph-free controls (a sparse partial-correlation network and a market-removed covariance) reproduce the two effects of the causal graph using only daily prices. I test those on point-in-time S&P 500 members, with a SPY beta hedge so the result is not just the market.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: 0.634, annual return: None, annual vol: None
- Where: Table 7, defactored-hrp at the 252-day window (also Section 5.3.2): net of 5 bps, 2007-2024, no risk-free rate subtracted. It is long-only and unhedged on 99 stocks and clusters on the DYNOTEARS skeleton, so it is not directly comparable with our hedged version.

## Notes from extraction to coding
- Exclude the SPY column from the stock set before any calculation.
- Drop any stock with zero return variance in the window.
- Single linkage must be written in numpy. Build a minimum spanning tree (Prim), then merge its edges in ascending distance with union-find. Break ties by the lower stock indices.
- Cluster ids are 0..N-1 for leaves and N+k for the k-th merge. At each merge the ordered member list is that of the lower id followed by that of the higher id, as in scipy.
- The Ledoit-Wolf sum of ||x_t x_t' - S||_F^2 can be computed as sum_t (x_t'x_t)^2 - T*||S||_F^2.
- To select the top pairs, take a stable sort of |r_ij| over the upper triangle.
- Residuals from the equal-weight market regression sum to zero across all stocks, so the full matrix is singular. This is harmless because it is never inverted and the full-set variance is never used. Floor cluster variances at 1e-12.
- If fewer than 20 stocks are eligible, return all zeros.
- No randomness. A first decision needs only the 253 closes.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review causalhrp-muthu-2026 --match yes` (or `--match no --note "..."`)
