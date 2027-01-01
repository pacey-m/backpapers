# Commodity Futures Basis: Long High-Basis, Short Low-Basis (`commodity-ew-gorton-2006`)

- Outcome: **published** on 2027-01-01 (AI-generated, unverified)
- Paper: Facts and Fantasies about Commodity Futures (Gary Gorton, K. Geert Rouwenhorst, 2006). https://doi.org/10.2469/faj.v62.n2.4083
- Found by: openalex (`doi:10.2469/faj.v62.n2.4083`); text used: full text (https://repec.som.yale.edu/icfpub/publications/2619.pdf), read in memory, references and proofs removed (5,040 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper states and tests its own active rule: each month, go long the half of commodity futures with the highest basis and short the half with the lowest. It can be computed from futures roll yields on 21 of the paper's 36 commodities, so it replaces the passive equal-weighted basket as the main entry.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: 0.76, annual return: 0.1004, annual vol: 0.1316
- Where: Table 8, column 'High - Low', 1959/7-2004/12, monthly rebalanced basis halves across all commodities, before costs (February 2005 working-paper version).

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 9, The Information Content of Futures Prices); our own choice: The list of 21 markets is the subset of the paper's commodities that our data covers.
- Rule 2: found in the paper (Section 9 and footnote 24); our own choice: The front contract is chosen by the engine's open-interest rule.
- Rule 3: found in the paper (Section 9)
- Rule 4: found in the paper (Section 9); our own choice: Leaving out the middle commodity when the count is odd.
- Rule 5: found in the paper (Section 9, Table 8 and discussion)
- Rule 6: found in the paper (Section 9)

## Notes from extraction to coding
Use the engine's annualised roll yield directly as the basis (positive = backwardation). Drop commodities with a NaN roll yield on the decision date, then compute k = floor(n/2). If k is 0, return all zero weights. Break ties deterministically, for example by ticker order. Gross exposure is exactly 2.0; guard against floating-point sums slightly above 2. No lookback is needed, so the first decision can be the first month-end available.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review commodity-ew-gorton-2006 --match yes` (or `--match no --note "..."`)
