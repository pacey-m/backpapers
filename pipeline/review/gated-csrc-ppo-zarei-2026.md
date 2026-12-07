# Gated Conformal Semantic Risk Control for a PPO Sector-ETF Allocator (`gated-csrc-ppo-zarei-2026`)

- Outcome: **not_replicable** on 2026-12-07 (AI-generated, unverified)
- Paper: Conformal Risk Certificates for Portfolio Optimization Under Uncertainty: A Gated Reinforcement-Learning Approach (Mohammad Zarei, Amirhossein MohammadpourAzari, Moslem Habibi, 2026). https://arxiv.org/abs/2611.14699
- Found by: arxiv (`arxiv:2611.14699`); text used: arXiv HTML (https://arxiv.org/html/2611.14699)
- Model: claude-opus-5-5
- Decision: not_replicable. The strategy is a PPO reinforcement-learning sector-ETF allocator whose risk gate is driven by daily risk states that Llama-3 extracts from a timestamped financial-news dataset. Neither the news text, the LLM extraction nor a trained RL policy can be rebuilt from free daily prices alone.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: 1.09, annual return: 0.117, annual vol: None
- Where: Table 5, Gated CSRC row: mean annual return and mean Sharpe averaged over the five annual walk-forward test folds, 2019-2023.

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review gated-csrc-ppo-zarei-2026 --match yes` (or `--match no --note "..."`)
