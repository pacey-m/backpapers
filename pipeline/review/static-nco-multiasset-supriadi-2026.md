# Static Nested Clustered Optimization on a Multi-Asset ETF Set (`static-nco-multiasset-supriadi-2026`)

- Outcome: **published** on 2026-12-20 (AI-generated, unverified)
- Paper: Market Regime-Based Multi-Asset Portfolio Optimization Using Nested Clustered Optimization for Tactical Asset Allocation (Supriadi, Bambang Siswoyo, 2026). https://arxiv.org/abs/2610.27751
- Found by: arxiv (`arxiv:2610.27751`); text used: arXiv HTML (https://arxiv.org/html/2610.27751)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The paper's best-performing specification, regime-agnostic Nested Clustered Optimization, can be rebuilt from daily prices of liquid multi-asset ETFs. The regime-conditioned HMM version is the paper's negative result and needs an unstable HMM fit, so it is not the one described.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: 1.242, annual return: 0.0578, annual vol: 0.0465
- Where: Table IV, NCO (No Regime) row, 56-month out-of-sample on the Indonesian universe; Sharpe is the zero-hurdle value from the Table IV note (excess Sharpe over a 5.75% risk-free rate is 0.0063).

## Notes from extraction to coding
Implement hierarchical clustering by hand (numpy only): average linkage on the distance matrix, cut the tree into M clusters, compute the silhouette score from the distance matrix. For the simplex projection use the sort-based Euclidean projection. Use a step size of 1/(2*largest eigenvalue of the covariance) or a small fixed value, and fall back to equal weights if the covariance is degenerate. Skip decisions until 504 sessions of history are available.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review static-nco-multiasset-supriadi-2026 --match yes` (or `--match no --note "..."`)
