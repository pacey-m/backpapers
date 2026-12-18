# DRL PPO Ensemble Portfolio with Rolling ESG Tilt (`drl-ppo-esg-tilt-adane-2026`)

- Outcome: **not_replicable** on 2026-12-18 (AI-generated, unverified)
- Paper: Deep Reinforcement Learning for ESG-Aware Sustainable Portfolio Management (Sharanya Adane, 2026). https://doi.org/10.2139/ssrn.7691078
- Found by: ssrn (`doi:10.2139/ssrn.7691078`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: not_replicable. The strategy needs per-stock ESG scores, which no free daily price series provides, and PPO agents trained on a stock universe, which the engine cannot train inside its price-only, numpy/pandas/math-only function. Only the abstract was available, and any price-only proxy would be a different strategy.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: 0.87, annual return: 0.1555, annual vol: None
- Where: Abstract: baseline DRL portfolio (0.87 Sharpe, 15.55% return) vs MVO (0.27, 11.66%); ESG-tilted portfolio 12.25% return. Figures taken from the abstract only.

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review drl-ppo-esg-tilt-adane-2026 --match yes` (or `--match no --note "..."`)
