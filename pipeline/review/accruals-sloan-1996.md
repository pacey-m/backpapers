# Accrual Anomaly: Low-Accrual minus High-Accrual Stocks (`accruals-sloan-1996`)

- Outcome: **not_replicable** on 2026-12-25 (AI-generated, unverified)
- Paper: Do Stock Prices Fully Reflect Information in Accruals and Cash Flows About Future Earnings? (Richard G. Sloan, 1996). https://doi.org/10.2308/tar-9608042309
- Found by: openalex (`doi:10.2308/tar-9608042309`); text used: abstract only (no open full text)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: not_replicable. The strategy sorts stocks on the accrual part of earnings, which is computed from balance sheet and income statement items. No free daily price series contains or approximates that information.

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
      `python -m pipeline review accruals-sloan-1996 --match yes` (or `--match no --note "..."`)
