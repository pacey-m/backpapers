# Operating Cash Flow to Price (Value-Glamour and Accruals) (`cfo-to-price-desai-2004`)

- Outcome: **not_replicable** on 2026-12-25 (AI-generated, unverified)
- Paper: Value-Glamour and Accruals Mispricing: One Anomaly or Two? (Hemang Desai, Shivaram Rajgopal, Mohan Venkatachalam, 2004). https://doi.org/10.2308/accr.2004.79.2.355
- Found by: openalex (`doi:10.2308/accr.2004.79.2.355`); text used: abstract only (no open full text)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: not_replicable. The signal is operating cash flow (earnings plus depreciation, adjusted for working-capital accruals) divided by market value, which requires firm-level accounting data. Daily prices give no reasonable proxy that would still test the paper's idea.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review cfo-to-price-desai-2004 --match yes` (or `--match no --note "..."`)
