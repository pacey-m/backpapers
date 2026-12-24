# Property Portfolio Return Predicting REIT Stock Returns (`ppr-reit-local-info-ling-2021`)

- Outcome: **not_replicable** on 2026-12-23 (AI-generated, unverified)
- Paper: Asset productivity, local information diffusion, and commercial real estate returns (David C. Ling, Chongyu Wang, Tingyu Zhou, 2021). https://doi.org/10.1111/1540-6229.12354
- Found by: openalex (`doi:10.1111/1540-6229.12354`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: not_replicable. The core signal is a property portfolio return (PPR): quarterly private-market returns by property type and metro area, weighted by each REIT's property holdings. This needs NCREIF-type appraisal or transaction data and property-level REIT holdings, and no free daily price series approximates either.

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
      `python -m pipeline review ppr-reit-local-info-ling-2021 --match yes` (or `--match no --note "..."`)
