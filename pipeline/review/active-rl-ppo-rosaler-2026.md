# Reinforcement-Learned Active Sector Tilts (PPO, Differential Information Ratio) (`active-rl-ppo-rosaler-2026`)

- Outcome: **not_replicable** on 2026-12-06 (AI-generated, unverified)
- Paper: Reinforcement Learning of Active Weights for Portfolio Optimization (Joshua Rosaler, Keiko Kimura, Hanyi Chen, Guanchao Feng, Dan Mbanga, 2026). https://arxiv.org/abs/2612.04137
- Found by: arxiv (`arxiv:2612.04137`); text used: arXiv HTML (https://arxiv.org/html/2612.04137)
- Model: claude-opus-5-5
- Decision: not_replicable. The paper's strategy is a PPO reinforcement-learning policy, an MLP with 256x256 hidden layers trained on 8 rolling years of data with three random seeds. The engine sees only about 700 sessions and allows only numpy, pandas and math, so it can neither train nor supply this model. The input features are price-based, but the trading rule exists only as the trained network.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: 0.882, annual return: 0.1719, annual vol: 0.2035
- Where: Table 2, Panels A/B, PPO row (cap-weighted benchmark runs), test period 2018-07-02 to 2026-09-25, net of costs, rf = 0. The paper also reports an information ratio of 0.692 vs the SPY-regression benchmark and 0.587 vs SPY; Panel C (equal-weighted benchmark) gives Sharpe 0.805 and IR 0.686.

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review active-rl-ppo-rosaler-2026 --match yes` (or `--match no --note "..."`)
