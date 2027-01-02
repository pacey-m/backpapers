# q-Factor Model Investment Factor: Low minus High Asset Growth (`q-investment-factor-hou-2015-2`)

- Outcome: **published** on 2027-01-02 (AI-generated, unverified)
- Paper: Digesting Anomalies: An Investment Approach (Kewei Hou, Chen Xue, Lu Zhang, 2015). https://doi.org/10.1093/rfs/hhu068
- Found by: openalex (`doi:10.1093/rfs/hhu068`); text used: full text (https://www.nber.org/papers/w18435.pdf), read in memory, references and proofs removed (8,924 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper defines its factors as fully specified long-short portfolios and reports their returns. Its investment factor can be built from prices and SEC-filed accounts of S&P 500 members; the price-only composite in the earlier entry does not appear in the paper.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 2); our own choice: SIC range for financials, S&P 500 universe, execution at the next close
- Rule 2: found in the paper (Table 1 caption); our own choice: mapping to SEC items and zero for missing deferred tax or preferred
- Rule 3: found in the paper (Table 1 caption); our own choice: filing date instead of announcement date; net income fallback
- Rule 4: found in the paper (Table 1 caption)
- Rule 5: found in the paper (Table 1 caption); our own choice: S&P 500 breakpoints and reconstruction of June market value
- Rule 6: found in the paper (Section 2); our own choice: S&P 500 breakpoints instead of NYSE
- Rule 7: found in the paper (Section 2); our own choice: market value on the decision date as the weight
- Rule 8: found in the paper (Section 2); our own choice: handling of empty portfolios

## Notes from extraction to coding
Formation year t is the year of the latest June month-end at or before the decision date (the end-of-June decision already uses the new sort). For the annual sort, take the fiscal year whose period end falls in calendar year t-1 (the latest one if there are two) and the fiscal year just before it; require positive lagged assets. Use the June-end close as the last close on or before June 30 of year t; a stock with no close there is left out until the next June. If the engine can give the June-end market value directly, use it instead of the price-ratio reconstruction. For ROE, order quarters by period end; the lagged quarter must be the immediately preceding fiscal quarter (period ends about 3 months apart), otherwise drop the stock. The negative-book-equity exclusion applies to that lagged-quarter book equity, the ROE denominator. Size and investment breakpoints are computed over eligible stocks with valid size and investment data; ROE breakpoints over eligible stocks with valid ROE. A stock needs all three assignments to be held. Value weights are normalised within each of the 18 cells before the one-sixth scaling, so each side sums to exactly 1 and gross exposure is 2. The first trade should be possible from the start of 2018, using the June 2017 sort.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review q-investment-factor-hou-2015-2 --match yes` (or `--match no --note "..."`)
