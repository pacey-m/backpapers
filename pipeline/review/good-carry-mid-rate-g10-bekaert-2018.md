# Good Carry: G10 Currency Carry without AUD, NOK and JPY (`good-carry-mid-rate-g10-bekaert-2018`)

- Outcome: **published** on 2027-01-01 (AI-generated, unverified)
- Paper: Good Carry, Bad Carry (Geert Bekaert, George Panayotov, 2020). https://doi.org/10.1017/s0022109019000887
- Found by: openalex (`doi:10.1017/s0022109019000887`); text used: full text (https://www.nber.org/system/files/working_papers/w25420/w25420.pdf), read in memory, references and proofs removed (5,900 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper defines its good carry trades in full: monthly, equal-weight, symmetric carry on fixed G-10 subsets. The first of them (G1, without AUD, NOK and JPY) needs only spot rates and interest-rate differences for its own currencies.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: 0.51, annual return: 0.0167, annual vol: 0.0329
- Where: Table 3, row G1 (NZD, GBP, SEK, CAD, USD, EUR, CHF), monthly excess returns 12/1984-6/2014, equal weights; the text states that return calculations include bid-ask transaction costs.

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section III.D, fixed subsets (trade G1, Table 3))
- Rule 2: found in the paper (Section II, carry trade design)
- Rule 3: found in the paper (Section II, subsets of N currencies); our own choice: Alphabetical ordering of ties.
- Rule 4: found in the paper (Section II, symmetric trade design)
- Rule 5: found in the paper (Section II, data and return calculation)

## Notes from extraction to coding
Express every difference as currency minus USD. For XXX_USD pairs use the pair's rate difference as is (assuming the engine reports base minus quote; check this). For USD_SEK, USD_CAD and USD_CHF flip the sign. Add USD with value 0 to the ranking of the seven. Sort by (difference descending, currency code ascending): positions 1-3 are long, 4 is dropped, 5-7 are short. If any of the six differences is missing on a decision date, return no change. Take the first position at the first month-end available.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review good-carry-mid-rate-g10-bekaert-2018 --match yes` (or `--match no --note "..."`)
