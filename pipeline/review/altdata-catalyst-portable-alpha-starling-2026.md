# Filing-Driven Catalyst Stock Picks on a Cash-Funded Equity/Treasury Core (`altdata-catalyst-portable-alpha-starling-2026`)

- Outcome: **not_replicable** on 2026-12-29 (AI-generated, unverified)
- Paper: Six-Factor Residual Attribution, Purged Walk-Forward Validation & Volatility-Parity Risk Governance (Starling Quantitative Research, 2026). https://doi.org/10.5281/zenodo.24222815
- Found by: openalex (`doi:10.5281/zenodo.24222815`); text used: full text (https://zenodo.org/records/24222816/files/RN-03-Six-Factor-Residual-Attribution-Starling-Quantitative.pdf), read in memory
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: not_replicable. The authors' strategy picks stocks from events in SEC filings and other alternative-data feeds (repurchase contracts, insider transactions, late-filing notices and others), which daily prices cannot reproduce. The equity/Treasury core underneath is only the carrier for those trades, not the strategy.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: 1.16, annual return: None, annual vol: None
- Where: Section 03, multiple-testing disclosure, p. 4: annualised Sharpe of 1.16 for the Graduated Core event pool (two-sided, 6-factor residual returns, 2022-2026), not for the combined portfolio. Section 05, p. 6, gives the portfolio (core plus overlay) a 10.48% CAGR with no Sharpe ratio.

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review altdata-catalyst-portable-alpha-starling-2026 --match yes` (or `--match no --note "..."`)
