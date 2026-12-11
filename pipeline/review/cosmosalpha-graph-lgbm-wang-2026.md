# CosmosAlpha: LLM Graph-Searched Factor Pool with LightGBM Top-50 Stock Selection (`cosmosalpha-graph-lgbm-wang-2026`)

- Outcome: **not_replicable** on 2026-12-11 (AI-generated, unverified)
- Paper: CosmosAlpha: Multi-Relational Graph Search with Pareto-Guided Exploration for LLM-Driven Alpha Mining (Zhan-He Wang, Zi-Yang Lang, Yi-Yang Li, Qing-Yu Lan, Yun-Song Piao, 2026). https://arxiv.org/abs/2611.04555
- Found by: arxiv (`arxiv:2611.04555`); text used: arXiv HTML (https://arxiv.org/html/2611.04555)
- Model: claude-opus-5-5
- Decision: not_replicable. The tradable output is a daily top-50 CSI 300 stock portfolio. It is driven by a LightGBM model trained on about 150 LLM-mined formulaic factors, and those factors are built from open, high, low, VWAP, volume and turnover. That needs an LLM search loop, non-close price fields and nine years of model training, none of which the engine's adjusted-close data can supply.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: 0.5332, annual return: 0.0844, annual vol: None
- Where: Table 1, CSI 300 test period 2021-2025, CosmosAlpha-Graph row: ARR 8.44% and IR 0.5332, before transaction costs. IR is annualised mean over standard deviation of absolute daily returns with no risk-free rate (Appendix B.3, 238 days per year). With 5 bps per side costs, Table 32 reports ARR 6.28% and IR 0.3897.

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review cosmosalpha-graph-lgbm-wang-2026 --match yes` (or `--match no --note "..."`)
