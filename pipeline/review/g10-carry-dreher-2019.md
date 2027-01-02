# G10 Carry Trade: Three High-Rate Against Three Low-Rate Currencies (`g10-carry-dreher-2019`)

- Outcome: **published** on 2027-01-02 (AI-generated, unverified)
- Paper: From carry trades to curvy trades (Ferdinand Dreher, Johannes Gräb, Thomas Kostka, 2019). https://doi.org/10.1111/twec.12877
- Found by: openalex (`doi:10.1111/twec.12877`); text used: full text (https://pure.rug.nl/ws/files/59906918/QBAR18029ENN.en.pdf), read in memory, references and proofs removed (6,069 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The headline curvature sort needs zero-coupon yield curves for every G10 country, which we do not have. The paper also forms and reports its own forward-discount carry portfolios on the same currencies, and our currency data can copy these faithfully.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: 0.27, annual return: 0.0234, annual vol: 0.0861
- Where: Table 3, forward discount sorting, k = 3 (three long, three short), monthly, 1991-2015, net of transaction costs (ECB Working Paper 2149 version).

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 2, p. 9)
- Rule 2: found in the paper (Section 3, p. 11); our own choice: The interest-rate difference stands in for the quoted forward discount.
- Rule 3: found in the paper (Section 5.1, p. 17); our own choice: Ordering of ties by currency code; choice of three per side among the paper's one to four.
- Rule 4: found in the paper (Section 3, p. 10)
- Rule 5: found in the paper (Section 5.1, p. 16)

## Notes from extraction to coding
Convert every pair to 'foreign currency minus USD': for XXX_USD pairs (EUR, GBP, AUD, NZD) use the pair's rate difference as given, if the engine defines it as base minus quote; for USD_XXX pairs (JPY, CHF, CAD, NOK, SEK) negate it. Check the engine's sign convention. Sort ascending by (difference rounded to 8 decimals, currency code): the first three are short, the last three are long. Target currency weight is +/-1/3; the pair weight equals the currency weight for XXX_USD and its negative for USD_XXX. If a currency lacks a rate or price on a decision date, leave it out of the ranking and still take three per side, provided at least six remain; otherwise hold cash. Make the first allocation on the first month-end with data.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review g10-carry-dreher-2019 --match yes` (or `--match no --note "..."`)
