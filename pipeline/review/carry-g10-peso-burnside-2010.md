# Equally Weighted Dollar Carry Trades (Peso Problem Paper) (`carry-g10-peso-burnside-2010`)

- Outcome: **published** on 2027-01-01 (AI-generated, unverified)
- Paper: Do Peso Problems Explain the Returns to the Carry Trade? (Craig Burnside, Martin Eichenbaum, Isaac Kleshchelski Y, Sergio Tavares Rebelo, 2011). https://doi.org/10.1093/rfs/hhq138
- Found by: openalex (`doi:10.1093/rfs/hhq138`); text used: full text (http://www.kellogg.northwestern.edu/faculty/rebelo/htm/Carry-trade-May2008-v6.pdf), read in memory, references and proofs removed (4,417 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper's main strategy is an equally weighted carry trade of individual currencies against the dollar, signalled only by the forward premium, which daily G10 rates and interest differentials reproduce. The earlier description was wrong: there is no ranking into high- and low-rate groups.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: 0.911, annual return: 0.0482, annual vol: 0.053
- Where: Table 2, equally-weighted carry trade of up to 20 currencies against the US dollar, February 1976 to July 2009, annualised, without transaction costs. For comparison, Table 5 (six currencies, February 1987 to April 2009, unhedged) reports a Sharpe ratio of 0.476.

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Table 2 notes); our own choice: Restricting the currencies to the nine non-dollar G10 currencies available to us.
- Rule 2: found in the paper (Appendix A)
- Rule 3: found in the paper (Section 1, Introduction); our own choice: Using the interest-rate difference in place of the forward premium.
- Rule 4: found in the paper (Section 4.1)
- Rule 5: found in the paper (Section 3, Data)

## Notes from extraction to coding
Take the sign of each pair's interest-rate difference as base-currency rate minus quote-currency rate, and check this convention against the engine. For XXX_USD: weight = +1/n if the difference is > 0, else -1/n. For USD_XXX: weight = -1/n if the difference is < 0 (foreign rate above the US rate), else +1/n. Leave out any pair with a missing price or rate and set n to the count of the remaining pairs. No price history is needed beyond the current observation, so the first month-end can trade. The year is set to 2011, the journal issue; advance online publication was in December 2010.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review carry-g10-peso-burnside-2010 --match yes` (or `--match no --note "..."`)
