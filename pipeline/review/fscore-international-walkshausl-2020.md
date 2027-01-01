# Piotroski FSCORE in International Stock Markets (`fscore-international-walkshausl-2020`)

- Outcome: **not_replicable** on 2027-01-01 (AI-generated, unverified)
- Paper: Piotroski’s FSCORE: international evidence (Christian Walkshäusl, 2020). https://doi.org/10.1057/s41260-020-00157-2
- Found by: openalex (`doi:10.1057/s41260-020-00157-2`); text used: full text (https://www.econstor.eu/bitstream/10419/288746/1/s41260-020-00157-2.pdf), read in memory, references and proofs removed (5,357 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: not_replicable. The paper's strategy ranks individual non-US stocks, from developed EAFE and emerging markets, on a score built entirely from annual financial statements. We have neither those stocks nor any accounting data, and US stocks would be a different market.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: 0.099, annual vol: None
- Where: Text under 'Return behavior of high- and low-FSCORE firms' (p. 111) and Table 3: developed EAFE markets, market-wide, equal-weighted high-minus-low size-adjusted spread, 0.79% a month, stated as about 9.9% a year (emerging markets: 0.95% a month, about 12.0% a year). Gross of costs, July 2000 to June 2018. No Sharpe ratio or volatility is reported.

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review fscore-international-walkshausl-2020 --match yes` (or `--match no --note "..."`)
