# G10 Carry by the Sign of the Interest Differential (`carry-g10-berge-2011`)

- Outcome: **published** on 2027-01-01 (AI-generated, unverified)
- Paper: Currency Carry Trades (Travis J. Berge, Òscar Jordà, Alan M. Taylor, 2011). https://doi.org/10.1086/658309
- Found by: openalex (`doi:10.1086/658309#cross-asset-futures-carry`); text used: full text (https://doi.org/10.3386/w16491), read in memory, references and proofs removed (5,958 characters)
- One of several strategies in this paper: Cross-asset futures carry: At each month-end, rank equity-index, Treasury, energy, metal, grain and livestock futures by annualised roll yield within each group, going long the higher-carry and short the lower-carry markets (ES=F, NQ=F, RTY=F, ZT=F, ZN=F, ZB=F, CL=F, NG=F, GC=F, HG=F, ZC=F, ZS=F, ZW=F, LE=F, HE=F). This applies the carry signal outside currencies.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper defines a naive carry strategy on nine G10 currencies against the US dollar, with direction set by the sign of the interest differential. Our daily currency pairs and interest rates support it in full.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: -0.47, annual return: None, annual vol: None
- Where: Table 2, top panel, 'Carry' column: equal-weighted portfolio of nine currencies against the USD, out of sample January 2004 to December 2008. The annual return is left empty because the table prints 2.9% while its monthly mean is negative.

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 4, A Trading Laboratory for the Carry Trade); our own choice: Using the euro pair for Germany.
- Rule 2: found in the paper (Section 4, data description)
- Rule 3: found in the paper (Section 4.1, Four Benchmark Carry Trade Strategies); our own choice: No position when the rates are equal or unavailable.
- Rule 4: found in the paper (Section 5, construction of portfolio returns); our own choice: Gross exposure of at most 100% of NAV, 1/9 per currency.

## What a second reading of the paper found
Sent back for correction before the code was written.

- Rules trade equity, Treasury and commodity futures on roll yield. The paper has no such strategy, not even as a side test; it studies only currencies. Use its naive carry: nine G10 currencies against USD, each long or short by the sign of the one-month interest differential, equally weighted, monthly. Available currency data can compute this. (the paper: "returns on a portfolio of nine major currencies versus the U.S. dollar")

## Notes from extraction to coding
Use the engine's annual interest-rate difference for each pair on the decision date. It should be positive when being long the pair earns interest (base rate above quote rate). Then weight = sign(difference) / 9 for every pair, including the USD_XXX pairs, with no further sign flip. Check this convention against the engine's definition. A NaN or exactly zero difference gives weight 0, and the other weights stay at 1/9. The portfolio is not forced to be neutral against the dollar. No price history is needed, so trade from the first month-end available.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review carry-g10-berge-2011 --match yes` (or `--match no --note "..."`)
