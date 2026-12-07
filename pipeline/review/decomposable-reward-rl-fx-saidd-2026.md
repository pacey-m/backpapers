# Reinforcement-Learning Forex Agent with Decomposable Reward and Realistic Execution (`decomposable-reward-rl-fx-saidd-2026`)

- Outcome: **not_replicable** on 2026-12-07 (AI-generated, unverified)
- Paper: Decomposable Reward Modeling and Realistic Environment Design for Reinforcement Learning-based Forex Trading (Nabeel Ahmad Saidd, 2026). https://doi.org/10.2139/ssrn.7686764
- Found by: ssrn (`doi:10.2139/ssrn.7686764`); text used: abstract only (no open full text)
- Model: claude-opus-5-5
- Decision: not_replicable. The paper trades EURUSD daily, but its signal is a deep reinforcement-learning policy. The state features, network, algorithm and training procedure are not described in the abstract. The engine cannot train and reproduce such a model deterministically with numpy/pandas inside a 700-session window.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review decomposable-reward-rl-fx-saidd-2026 --match yes` (or `--match no --note "..."`)
