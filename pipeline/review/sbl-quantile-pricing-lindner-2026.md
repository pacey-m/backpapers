# Multi-Horizon Quantile Forecasting and Game-Theoretic Fee Pricing for Taiwan SBL (`sbl-quantile-pricing-lindner-2026`)

- Outcome: **not_replicable** on 2026-12-18 (AI-generated, unverified)
- Paper: Multi-Horizon Quantile Forecasting and Game-Theoretic Rate Pricing for Taiwan Securities Borrowing and Lending (Henrik Lindner, 2026). https://doi.org/10.6084/m9.figshare.35234416
- Found by: openalex (`doi:10.6084/m9.figshare.35234416`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: not_replicable. The paper forecasts and prices Taiwan securities-lending fee rates for lenders. The core signal and the P&L both depend on TWSE SBL fee quotes and fill data, which no free daily price series can supply, and it is not a tradable price strategy.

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
      `python -m pipeline review sbl-quantile-pricing-lindner-2026 --match yes` (or `--match no --note "..."`)
