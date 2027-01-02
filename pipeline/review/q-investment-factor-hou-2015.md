# q-Factor Investment Factor: Low Minus High Asset Growth (`q-investment-factor-hou-2015`)

- Outcome: **published** on 2027-01-02 (AI-generated, unverified)
- Paper: Digesting Anomalies: An Investment Approach (Kewei Hou, Chen Xue, Lu Zhang, 2015). https://doi.org/10.1093/rfs/hhu068
- Found by: openalex (`doi:10.1093/rfs/hhu068`); text used: full text (https://www.nber.org/papers/w18435.pdf), read in memory, references and proofs removed (8,924 characters), cut to the first 200,000 of 251,253 characters
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper builds its own long-short factor portfolios and reports their returns, and the investment factor (low minus high asset growth, sorted jointly with size and ROE) can be computed in full from S&P 500 prices and filed accounts. The earlier price-only composite is not a strategy in this paper.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 2, p. 4); our own choice: SIC 6000-6999 as the definition of financials; testing the latest quarterly book equity
- Rule 2: found in the paper (Table 1 caption); our own choice: mapping to filed items and missing values treated as zero
- Rule 3: found in the paper (Section 2, p. 6)
- Rule 4: found in the paper (Table 1 caption)
- Rule 5: found in the paper (Table 1 caption); our own choice: reconstruction of June market equity; median taken over S&P 500 members
- Rule 6: found in the paper (Section 2, p. 5); our own choice: breakpoints from S&P 500 members
- Rule 7: found in the paper (Table 1 caption); our own choice: 6-month staleness limit; filing date instead of announcement date
- Rule 8: found in the paper (Table 1 caption); our own choice: breakpoints from S&P 500 members
- Rule 9: found in the paper (Table 1 caption); our own choice: weights use market value on the decision date
- Rule 10: found in the paper (Table 1 caption); our own choice: handling of empty portfolios

## Notes from extraction to coding
Use fiscal years by period end: the latest one ending in calendar year t-1 and the one immediately before it. On the June month-end decision itself, use the new year t sort, where the June price equals today's price. Take the June price as the last available adjusted close on or before the last session of June; skip the stock if it is missing. Compute the breakpoints over the stocks that have all three measures. Normalise each side to exactly 1.0 so gross exposure does not exceed 2 through rounding. A stock whose shares or market value is missing is excluded. If either side has no stocks, hold nothing.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review q-investment-factor-hou-2015 --match yes` (or `--match no --note "..."`)
