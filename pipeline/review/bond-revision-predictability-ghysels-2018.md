# Treasury Return Forecasts from Real-Time Macro Data and Revisions (`bond-revision-predictability-ghysels-2018`)

- Outcome: **not_replicable** on 2026-12-19 (AI-generated, unverified)
- Paper: Forecasting through the Rearview Mirror: Data Revisions and Bond Return Predictability (Éric Ghysels, Casidhe Horan Troyer, Emanuel Moench, 2018). https://doi.org/10.1093/rfs/hhx098
- Found by: openalex (`doi:10.1093/rfs/hhx098`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: not_replicable. The paper's predictors are real-time vintages of macroeconomic releases, their later revisions, and survey forecasts. No free daily price series carries this information, so the return-forecasting rule cannot be rebuilt from Yahoo data.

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
      `python -m pipeline review bond-revision-predictability-ghysels-2018 --match yes` (or `--match no --note "..."`)
