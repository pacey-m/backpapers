# LineageEvo: LLM Evolutionary Alpha Factor Mining with TopK-Dropout Portfolio (`lineageevo-factor-mining-liu-2026`)

- Outcome: **not_replicable** on 2026-12-21 (AI-generated, unverified)
- Paper: Lineage-Aware Search Control for LLM-Based Evolutionary Factor Mining (Xintong Liu, Chenkai Zhang, Yanzhao Ma, Peng Yang, 2026). https://arxiv.org/abs/2610.29663
- Found by: arxiv (`arxiv:2610.29663`); text used: arXiv HTML (https://arxiv.org/html/2610.29663)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: not_replicable. The paper's contribution is an LLM-driven evolutionary search procedure for discovering factor formulas. The final factors are not published, and the search needs LLM calls and a training/validation protocol that the engine cannot run. No fixed, implementable trading signal can be extracted.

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
      `python -m pipeline review lineageevo-factor-mining-liu-2026 --match yes` (or `--match no --note "..."`)
