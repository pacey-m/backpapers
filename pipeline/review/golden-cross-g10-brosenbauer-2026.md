# Golden Cross on Nine G10 Currencies (`golden-cross-g10-brosenbauer-2026`)

- Outcome: **published** on 2027-01-02 (AI-generated, unverified)
- Paper: A Profitable Backtest That Fails: Testing the Golden Cross on Nine G10 Currencies with Criteria Fixed in Advance (Fidelio Brosenbauer, Paul Salmeyer, 2026). https://doi.org/10.5281/zenodo.25795904
- Found by: openalex (`doi:10.5281/zenodo.25795904`); text used: full text (https://zenodo.org/records/25795905/files/Golden_Cross_Paper.pdf), read in memory, references and proofs removed (963 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper fully defines a long/short 50/200-day moving-average crossover on the nine G10 currencies against the dollar and reports its results. The engine can compute it on the same market from daily rates.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: 0.11, annual return: 0.008, annual vol: 0.066
- Where: Table 3, p. 4, row 24 Nov 1999 to 18 Dec 2026: daily valuation of the 50/200 rule on a constant USD 900,000, after fees and slippage, without overnight interest.

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 2, Table 1, Markets)
- Rule 2: found in the paper (Abstract)
- Rule 3: found in the paper (Section 2, Table 1, Long)
- Rule 4: found in the paper (Section 2, Table 1, Short)
- Rule 5: found in the paper (Section 2, Table 1, First trade)
- Rule 6: found in the paper (Section 2, Table 1, Size); our own choice: Sizing as one ninth of NAV, and resetting all positions only on days when some currency changes side.
- Rule 7: found in the paper (Section 2, Table 1, Execution)

## Notes from extraction to coding
For USD_JPY, USD_CHF, USD_CAD, USD_SEK and USD_NOK, compute both averages on 1/price (the average of inverses, not the inverse of the average) and flip the sign of the pair weight: long the foreign currency means a negative weight on USD_XXX. The state must be deterministic from the history window alone: the side is sign(SMA50 - SMA200) on the current day. If the two are exactly equal, use the last day in the window where they differed. Return 'no change' unless some currency's side today differs from its side on the previous session, or it is the first decision (no positions yet), in which case set all nine weights. Drop NaNs per pair before averaging. A pair with fewer than 200 observations gets zero weight.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review golden-cross-g10-brosenbauer-2026 --match yes` (or `--match no --note "..."`)
