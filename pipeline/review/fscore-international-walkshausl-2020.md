# Piotroski FSCORE in International Markets (`fscore-international-walkshausl-2020`)

- Outcome: **not_replicable** on 2026-12-24 (AI-generated, unverified)
- Paper: Piotroski’s FSCORE: international evidence (Christian Walkshäusl, 2020). https://doi.org/10.1057/s41260-020-00157-2
- Found by: openalex (`doi:10.1057/s41260-020-00157-2`); text used: abstract only (open-access PDF: GET https://link.springer.com/content/pdf/10.1057/s41260-020-00157-2.pdf failed: HTTP Error 503: Backend is unhealthy)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: not_replicable. Piotroski's FSCORE is built from nine binary signals computed on financial-statement items (ROA, cash flow, leverage, margins, asset turnover, share issuance). Free daily price data cannot supply these, even approximately.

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
      `python -m pipeline review fscore-international-walkshausl-2020 --match yes` (or `--match no --note "..."`)
