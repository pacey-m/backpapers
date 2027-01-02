# q-Factor Model ROE Factor: High minus Low Return on Equity (`q-roe-factor-hou-2015`)

- Outcome: **published** on 2027-01-02 (AI-generated, unverified)
- Paper: Digesting Anomalies: An Investment Approach (Kewei Hou, Chen Xue, Lu Zhang, 2015). https://doi.org/10.1093/rfs/hhu068
- Found by: openalex (`doi:10.1093/rfs/hhu068#q-factor-roe-factor`); text used: full text (https://www.nber.org/papers/w18435.pdf), read in memory, references and proofs removed (8,924 characters), cut to the first 200,000 of 251,253 characters
- One of several strategies in this paper: q-factor ROE factor: Monthly, from the same 2x3x3 value-weighted sort on size, asset growth and quarterly ROE: long the six high-ROE portfolios and short the six low-ROE portfolios, each side equally averaged. US stocks with filed accounts.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper defines the ROE factor as a monthly long-short portfolio from a 2x3x3 sort and reports its average return. It can be built from S&P 500 members' prices and filed accounts, with changes the data force.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 2, p. 4); our own choice: The SIC range 6000-6999 for financials, and applying the screen to the latest quarterly book equity.
- Rule 2: found in the paper (Table 1 caption); our own choice: Treating missing deferred taxes or preferred stock as zero.
- Rule 3: found in the paper (Table 1 caption); our own choice: Falling back to net income when the item is missing.
- Rule 4: found in the paper (Section 2, p. 5); our own choice: Filing date instead of announcement date, and the 6-month staleness limit.
- Rule 5: found in the paper (Table 1 caption); our own choice: Median of S&P 500 members and the reconstruction of June market value.
- Rule 6: found in the paper (Table 1 caption); our own choice: Breakpoints from S&P 500 members instead of NYSE stocks.
- Rule 7: found in the paper (Section 2, p. 5); our own choice: Breakpoints from S&P 500 members; the decision is taken at the preceding month-end.
- Rule 8: found in the paper (Section 2, p. 5); our own choice: Value weights taken from market value on the decision date.
- Rule 9: found in the paper (Section 2, p. 6); our own choice: Scaling each leg to 100% of NAV and the handling of empty cells.

## Notes from extraction to coding
Decide on the last session of each month. Formation year t is the current year if the decision month is June or later, otherwise the previous year. The June reference price is the last session of June of year t, at most about 250 sessions back.

Fiscal year 'ending in calendar year t-1' is chosen by period end date. The prior fiscal year is the one ending about 12 months earlier. The lagged quarter for ROE is the fiscal quarter immediately before the latest one (period end about 3 months earlier); if it is absent, drop the stock rather than using an older quarter.

The negative book equity screen and the ROE denominator use the same quarterly book equity definition. Screen on the latest filed quarter and also require a positive lagged book equity.

Breakpoints: size uses the median (small = at or below it). Investment and ROE use the 30th and 70th percentiles (low = at or below the 30th, high = above the 70th). All three sorts are independent and computed over the same eligible set.

Companies with several share classes in the index should not be double counted in value weights if the data show the same company market value for each class; split it between the classes.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review q-roe-factor-hou-2015 --match yes` (or `--match no --note "..."`)
