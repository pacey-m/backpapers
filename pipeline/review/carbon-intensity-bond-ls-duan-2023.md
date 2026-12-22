# Low-Minus-High Carbon Intensity Corporate Bond Portfolios (`carbon-intensity-bond-ls-duan-2023`)

- Outcome: **not_replicable** on 2026-12-22 (AI-generated, unverified)
- Paper: Is Carbon Risk Priced in the Cross Section of Corporate Bond Returns? (Tinghua Duan, Frank Weikai Li, Quan Wen, 2023). https://doi.org/10.1017/s0022109023000832
- Found by: openalex (`doi:10.1017/s0022109023000832`); text used: open-access PDF (https://www.cambridge.org/core/services/aop-cambridge-core/content/view/159EF28B4F84CA2D9D9D356D44E47E27/S0022109023000832a.pdf/div-class-title-is-carbon-risk-priced-in-the-cross-section-of-corporate-bond-returns-div.pdf), read in memory
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: not_replicable. The signal is firm-level scope 1 carbon emissions intensity from Trucost, sorted within industries and applied to individual corporate bonds from TRACE. Neither the emissions data nor bond-level prices are available as free daily price series, and no price-only proxy reproduces the within-industry sort.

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
      `python -m pipeline review carbon-intensity-bond-ls-duan-2023 --match yes` (or `--match no --note "..."`)
