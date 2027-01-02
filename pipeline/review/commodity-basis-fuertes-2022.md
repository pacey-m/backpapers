# Commodity Futures Term Structure Long-Short (Weekly Basis Quartiles) (`commodity-basis-fuertes-2022`)

- Outcome: **published** on 2027-01-02 (AI-generated, unverified)
- Paper: Risk‐neutral skewness and commodity futures pricing (Ana-María Fuertes, Zhenya Liu, Weiqing Tang, 2022). https://doi.org/10.1002/fut.22308
- Found by: openalex (`doi:10.1002/fut.22308#commodity-term-structure-long-short`); text used: full text (https://openaccess.city.ac.uk/id/eprint/27562/1/Risk_Neutral_Skewness_and_Commodity_Futures_Pricing.pdf), read in memory, references and proofs removed (10,030 characters)
- One of several strategies in this paper: Commodity term structure long-short: Each week, sort commodity futures on the log front-to-second contract price ratio divided by the maturity gap. Buy the most backwardated quartile and short the most contangoed quartile.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper builds and reports a weekly high-minus-low quartile portfolio on the commodity futures basis, which our futures prices and roll yield can reproduce. It is a carry signal, distinct from the realized-skewness entry already in the library.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 4.1 Data, p. 9); our own choice: Restriction to the 18 markets available to us.
- Rule 2: found in the paper (Section 4.1 Data, p. 10); our own choice: Using the next session of the week when there is no Tuesday session.
- Rule 3: found in the paper (Section 4.2.2, p. 13); our own choice: Leaving out a market with no value on the decision date.
- Rule 4: found in the paper (Section 4.2.3, p. 15); our own choice: floor(N/4) markets per side and tie-breaking by ticker order.
- Rule 5: found in the paper (Section 5.1, p. 16); our own choice: Reading fully collateralised as 50% of NAV on each side.
- Rule 6: found in the paper (Section 4.2.3, p. 15)

## Notes from extraction to coding
Use rebalance D and return 'no change' except on the weekly decision day. A session is a decision day if its weekday is Tuesday or later (weekday >= 1) and the previous session is either in an earlier ISO week or has weekday < 1 (Monday). Use the roll yield of the decision date only, with no averaging or forward filling. Drop NaN values before ranking. If fewer than 4 markets have a value, set all weights to zero. Sort with a stable sort on (roll yield, ticker) so ties resolve deterministically. No return history or warm-up is needed beyond the roll yield itself.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review commodity-basis-fuertes-2022 --match yes` (or `--match no --note "..."`)
