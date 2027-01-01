# G10 Dollar Carry Trade (`dollar-carry-daniel-2017`)

- Outcome: **published** on 2027-01-01 (AI-generated, unverified)
- Paper: The Carry Trade: Risks and Drawdowns (Kent Daniel, Robert J. Hodrick, Zhongjin Lu, 2017). https://doi.org/10.1561/104.00000051
- Found by: openalex (`doi:10.1561/104.00000051`); text used: full text (https://doi.org/10.3386/w20433), read in memory, references and proofs removed (7,371 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper's dollar carry portfolio needs only G10 exchange rates and short-term interest rates, which the forex data covers for all nine currencies against the dollar. The one-sentence entry was essentially right, and this version adds equal 1/9 weights, monthly rebalancing and the tie case (a median equal to the US rate sells).

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: 0.68, annual return: 0.0554, annual vol: 0.0818
- Where: Table 8, Panel A, column EQ-USD, full sample 1976:02-2013:08, monthly excess returns before transaction costs (NBER Working Paper 20433 version).

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 3 (data); Section 8, footnote 18 (monthly rebalancing))
- Rule 2: found in the paper (Section 4, definition of the equal-weighted strategy)
- Rule 3: found in the paper (Section 6.1, Decomposition of Carry Trade)
- Rule 4: found in the paper (Section 6.2, Pure Dollar Factor)
- Rule 5: found in the paper (Section 6.2, Pure Dollar Factor)
- Rule 6: found in the paper (Section 4, Unconditional Results on the Carry Trade)

## Notes from extraction to coding
Each pair's interest-rate difference is assumed to be base minus quote, so the foreign-minus-US difference is the pair value for XXX_USD and its negative for USD_XXX; check this sign convention against the engine. The foreign-currency position sign s is +1 if median > 0, else -1. The weight is s/N for XXX_USD and -s/N for USD_XXX. If a currency has no rate or price on the decision date, leave it out of both the median and the weights; with an even N, use the ordinary median (mean of the two middle values). If no rates are available, hold nothing. Take the position at the first month-end with data; no warm-up is needed.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review dollar-carry-daniel-2017 --match yes` (or `--match no --note "..."`)
