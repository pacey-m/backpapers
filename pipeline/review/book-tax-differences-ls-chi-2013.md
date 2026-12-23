# Book-Tax Difference (TI/BI) Long-Short (`book-tax-differences-ls-chi-2013`)

- Outcome: **not_replicable** on 2026-12-23 (AI-generated, unverified)
- Paper: Mispricing of Book-Tax Differences and the Trading Behavior of Short Sellers and Insiders (Sabrina S. Chi, Morton Pincus, Siew Hong Teoh, 2013). https://doi.org/10.2308/accr-50644
- Found by: openalex (`doi:10.2308/accr-50644`); text used: abstract only (open-access PDF: HTTP 403 for https://escholarship.org/content/qt8fp548xr/qt8fp548xr.pdf?t=npoe15)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: not_replicable. The core signal is the ratio of taxable income to book income (and its temporary component), which needs financial-statement and tax footnote data. No price series can proxy it, and the short-seller and insider trading parts need short-interest and insider filings.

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
      `python -m pipeline review book-tax-differences-ls-chi-2013 --match yes` (or `--match no --note "..."`)
