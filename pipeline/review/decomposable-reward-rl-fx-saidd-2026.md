# Hourly Forex Trading with a Double DQN Agent and Decomposed Reward (`decomposable-reward-rl-fx-saidd-2026`)

- Outcome: **not_replicable** on 2026-12-29 (AI-generated, unverified)
- Paper: Decomposable Reward Modeling and Realistic Environment Design for Reinforcement Learning-based Forex Trading (Nabeel Ahmad Saidd, 2026). https://doi.org/10.2139/ssrn.7686764
- Found by: ssrn (`doi:10.2139/ssrn.7686764`); text used: full text (https://arxiv.org/html/2604.00031), read in memory, references and proofs removed (941 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: not_replicable. The strategy is a neural-network policy trained by Double DQN on hourly OHLCV forex bars over one million steps. Our currency data is daily reference rates only, and a daily rule or a different signal would be another strategy.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: 0.765, annual return: 0.1482, annual vol: 0.0411
- Where: Tables 10 and 11: Double DQN with the full reward (r7) on EUR/USD. These are measured on the training data, not out of sample. The reported Sharpe ratio does not appear consistent with the reported annual return and volatility.

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review decomposable-reward-rl-fx-saidd-2026 --match yes` (or `--match no --note "..."`)
