# Downside Nested Clustered Optimization Multi-Asset ETF Allocation (ST-GAT-NCO proxy) (`stgat-nco-proxy-supriadi-2026`)

- Outcome: **published** on 2026-12-15 (AI-generated, unverified)
- Paper: Dynamic Spatio-Temporal Graph Attention Networks with Nested Clustered Optimization for Multi-Asset Portfolios (Supriadi, 2026). https://arxiv.org/abs/2611.19903
- Found by: arxiv (`arxiv:2611.19903`); text used: arXiv HTML (https://arxiv.org/html/2611.19903)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The graph-attention embeddings cannot be trained within the engine, but the downstream pipeline of clustering, two-stage downside NCO on 13 liquid ETFs, and turnover smoothing can be approximated with monthly ETF prices. Replacing the learned embeddings with a correlation-based angular distance is a loose proxy, so confidence is low.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: 0.3, annual return: 0.0532, annual vol: 0.0661
- Where: Table I, Proposed ST-GAT-NCO row (Jan 2020 - Jan 2026 out of sample, net of 10 bps); Sharpe is the excess Sharpe over a 3.5% risk-free rate.

## Notes from extraction to coding
Month-end closes come from daily adjusted data; drop the first partial month. Implement Ward clustering and silhouette in numpy, and break ties deterministically (lowest index). With 12 assets, cluster sizes of 1 are possible, so a singleton cluster gets weight 1 within the cluster and silhouette 0 for that point. SHV has very low variance, so the 0.25 cap and the cluster bounds matter. Weights must sum to 1. Use a projected-gradient simplex solver with a fixed iteration count.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review stgat-nco-proxy-supriadi-2026 --match yes` (or `--match no --note "..."`)
