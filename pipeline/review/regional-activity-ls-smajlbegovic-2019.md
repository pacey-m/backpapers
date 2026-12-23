# Predicted Regional Economic Activity Long-Short (`regional-activity-ls-smajlbegovic-2019`)

- Outcome: **not_replicable** on 2026-12-23 (AI-generated, unverified)
- Paper: Regional Economic Activity and Stock Returns (Esad Smajlbegovic, 2019). https://doi.org/10.1017/s0022109018001126
- Found by: openalex (`doi:10.1017/s0022109018001126`); text used: open-access PDF (https://www.cambridge.org/core/services/aop-cambridge-core/content/view/814EBCA9357DEE2CCE65B62184963E28/S0022109018001126a.pdf/div-class-title-regional-economic-activity-and-stock-returns-div.pdf), read in memory
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: not_replicable. The signal needs firm-level state citation shares extracted from 10-K text and the Philadelphia Fed State Leading Indexes. Neither is available from Yahoo daily prices, so the strategy cannot be approximated.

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
      `python -m pipeline review regional-activity-ls-smajlbegovic-2019 --match yes` (or `--match no --note "..."`)
