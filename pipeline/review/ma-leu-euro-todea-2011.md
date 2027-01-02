# Moving Average Rule on the Romanian Leu / Euro Rate (`ma-leu-euro-todea-2011`)

- Outcome: **not_replicable** on 2027-01-02 (AI-generated, unverified)
- Paper: TECHNICAL ANALYSIS AND STOCHASTIC PROPERTIES OF EXCHANGE RATE MOVEMENTS :E MPIRICAL EVIDENCE FROM THE ROMANIAN CURRENCY MARKET (Alexandru Todea, Adrian Zoica, 2011). https://www.ipe.ro/rjef/rjef1_11/rjef1_2011p175-192.pdf
- Found by: openalex (`title:technical analysis and stochastic properties of exchange rate movements e mpirical evidence from the romanian currency market`); text used: full text (https://www.ipe.ro/rjef/rjef1_11/rjef1_2011p175-192.pdf), read in memory, references and proofs removed (6,375 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: not_replicable. The paper states and tests a moving average rule, but only on the Romanian leu against the euro, an emerging-market currency our data does not cover. Running the rule on a G10 pair would move it to another market.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: 0.037, annual vol: None
- Where: Table 2, row 2004-2008 with the (10, 172, 0.1%) rule, tested out of sample: annualised average return of 3.70% against -2.60% for buy-and-hold. No Sharpe ratio or volatility is reported for the strategy.

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review ma-leu-euro-todea-2011 --match yes` (or `--match no --note "..."`)
