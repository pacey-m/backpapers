# Accrual Anomaly Long-Short under q-Theory (`accrual-qtheory-spread-wu-2010`)

- Outcome: **not_replicable** on 2026-12-22 (AI-generated, unverified)
- Paper: The q‐Theory Approach to Understanding the Accrual Anomaly (Jin Ginger Wu, LU ZHANG, Frank Zhang, 2010). https://doi.org/10.1111/j.1475-679x.2009.00353.x
- Found by: openalex (`doi:10.1111/j.1475-679x.2009.00353.x`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: not_replicable. The paper's accrual-based trading strategy sorts stocks on balance-sheet accruals (working capital investment), which needs accounting data that no free daily price series provides. Even approximately, prices alone cannot reproduce it.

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
      `python -m pipeline review accrual-qtheory-spread-wu-2010 --match yes` (or `--match no --note "..."`)
