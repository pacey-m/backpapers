# Greenness and Transparency Factor (European Stocks) (`greenness-transparency-factor-alessi-2021`)

- Outcome: **not_replicable** on 2027-01-01 (AI-generated, unverified)
- Paper: What greenium matters in the stock market? The role of greenhouse gas emissions and environmental disclosures (Lucia Alessi, Elisa Ossola, Roberto Panzica, 2021). https://doi.org/10.1016/j.jfs.2021.100869
- Found by: openalex (`doi:10.1016/j.jfs.2021.100869`); text used: full text (https://boa.unimib.it/bitstream/10281/362690/1/JFS_2021.pdf), read in memory, references and proofs removed (6,110 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: not_replicable. The authors form a long-short portfolio (greener, transparent firms minus non-disclosing firms in high-emission sectors) and report its return. Building it needs European individual stocks, Bloomberg environmental disclosure scores, firm emissions, revenues, market values and industry codes, none of which we have.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: -0.0435, annual vol: None
- Where: Table 3, p. 7: annualised mean of the greenness and transparency factor fg (top quintile minus brown, gamma = 0.5), January 2006 to August 2018, read as percent; gross of costs. No Sharpe ratio is reported for the long-short factor (Table 1 gives them only for the separate long portfolios). The table's standard deviation is not used because its units are unclear.

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review greenness-transparency-factor-alessi-2021 --match yes` (or `--match no --note "..."`)
