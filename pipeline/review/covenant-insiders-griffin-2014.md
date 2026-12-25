# Insider Trading Around Debt Covenant Violation Disclosures (`covenant-insiders-griffin-2014`)

- Outcome: **not_replicable** on 2026-12-25 (AI-generated, unverified)
- Paper: Insightful Insiders? Insider Trading and Stock Return around Debt Covenant Violation Disclosures (Paul A. Griffin, David H. Lont, Kate McClune, 2014). https://doi.org/10.1111/abac.12025
- Found by: openalex (`doi:10.1111/abac.12025`); text used: open-access PDF (https://ir.wgtn.ac.nz/bitstreams/aee6199e-7201-4fe0-aff1-6d9d4081eec6/download), read in memory
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: not_replicable. The signal is insider buying and selling around first-time covenant violation disclosures in SEC filings. It needs insider transaction records and filing text, and daily prices cannot stand in for either.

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
      `python -m pipeline review covenant-insiders-griffin-2014 --match yes` (or `--match no --note "..."`)
