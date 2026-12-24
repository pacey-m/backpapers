# Accruals Quality Premium Across Countries and Tax-Year Seasonality (`accruals-quality-seasonality-zhang-2018`)

- Outcome: **not_replicable** on 2026-12-24 (AI-generated, unverified)
- Paper: Accruals Quality, Stock Return Seasonality, and the Cost of Equity Capital: International Evidence (Lijuan Zhang, Mark D. Wilson, 2018). https://doi.org/10.1111/1911-3846.12407
- Found by: openalex (`doi:10.1111/1911-3846.12407`); text used: abstract only (open-access PDF: HTTP 403 for https://onlinelibrary.wiley.com/doi/pdfdirect/10.1111/1911-3846.12407)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: not_replicable. The core signal, accruals quality, is the dispersion of residuals from regressions of working-capital accruals on cash flows, so it needs firm-level accounting data that no free daily price series provides. A price-only proxy would not test the paper's idea.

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
      `python -m pipeline review accruals-quality-seasonality-zhang-2018 --match yes` (or `--match no --note "..."`)
