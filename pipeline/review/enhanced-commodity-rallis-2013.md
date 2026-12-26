# Term Structure and Momentum Tilts on a Commodity Index (`enhanced-commodity-rallis-2013`)

- Outcome: **published** on 2026-12-26 (AI-generated, unverified)
- Paper: Strategic and Tactical Roles of Enhanced Commodity Indices (Georgios Rallis, Joëlle Miffre, Ana-María Fuertes, 2013). https://doi.org/10.1002/fut.21571
- Found by: openalex (`doi:10.1002/fut.21571`); text used: open-access PDF (https://openaccess.city.ac.uk/id/eprint/6419/1/SSRN_JFM3_9Feb2012_FINAL.pdf), read in memory, references and proofs removed (3,517 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The momentum and term-structure signals need only futures returns and roll yields, which the engine provides. I test the enhanced index minus its base index (the paper's reported spread), so the result does not simply repeat long commodity exposure.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: 0.0242, annual vol: None
- Where: Table V, Panel A, TS/Momentum column, DJ-UBSCI: annualised mean spread of the enhanced index over the base index, gross of costs, 1991-2008 (the S&P-GSCI figure is 0.0288). No Sharpe ratio is reported for the spread. The 0.2997 (DJ-UBSCI) and 0.3266 (S&P-GSCI) Sharpe ratios in the table are for the long-only enhanced indices, so they are not comparable.

## Notes from extraction to coding
Use the engine's annualised roll yield for each front future on the decision date; a NaN makes the market ineligible. Daily returns are the pct_change of the back-adjusted series, and only returns dated in the decision date's calendar month count. Do not forward-fill missing prices to create zero returns.

Compute the median over eligible markets only. Ties in momentum ranks are broken by the order of the instruments list. If the upper group is empty (all roll yields equal), return all zeros.

With odd N, the median market falls in the lower group. Every ticker in the universe should get an explicit weight, zero if ineligible.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review enhanced-commodity-rallis-2013 --match yes` (or `--match no --note "..."`)
