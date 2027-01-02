# Monthly Reversal on the Last Five Days' Returns (`last-week-reversal-krecetovs-2016`)

- Outcome: **published** on 2027-01-02 (AI-generated, unverified)
- Paper: Essays on empirical asset pricing (Aleksejs Krecetovs, 2016). https://doi.org/10.25560/44527
- Found by: openalex (`doi:10.25560/44527`); text used: full text (https://spiral.imperial.ac.uk/server/api/core/bitstreams/a47b10f6-80c1-4b33-b35c-8eb2fea9a9d3/content), read in memory, references and proofs removed (31,809 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. Chapter 4 of the thesis defines and tests monthly long-short decile strategies on individual US stocks that need only daily prices, industry codes and market values. The main one described here is the author's 5-day reversal factor (la5), which the thesis presents as explaining the acceleration profits.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: 0.95, annual return: 0.19, annual vol: None
- Where: Section 4.4 text discussing Table 4.2 Panel B: annualised Sharpe ratio and return of the la5 low-minus-high strategy, value-weighted deciles of CRSP stocks, 1993-2014, gross of transaction costs.

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 4.3, Data, Signals); our own choice: Requiring a market value; leaving out the paper's 5-dollar and NYSE-decile filters, which index members pass.
- Rule 2: found in the paper (Section 4.3, Data, Signals, around Equation 4.2)
- Rule 3: found in the paper (Section 4.3, Data, Signals); our own choice: Equal-weighted industry average; unmatched or missing SIC codes go to 'Other'.
- Rule 4: found in the paper (Section 4.4, Portfolio sorts and LMH strategies); our own choice: Breakpoints computed over all eligible members.
- Rule 5: found in the paper (Section 4.4, Portfolio sorts and LMH strategies)
- Rule 6: found in the paper (Section 4.4, Portfolio sorts and LMH strategies)

## Notes from extraction to coding
Decide only on the last session of each month. Daily returns for la5 are P_t/P_(t-1)-1 for the last five sessions of the month, so six closes are needed. Do not forward-fill missing prices; drop the stock for that month instead. Market value is the one supplied by SP500_ACCOUNTS (shares outstanding times price); drop stocks without it. The accounting items themselves are not used. Hard-code the Fama-French 49 industry SIC ranges (Siccodes49 from Kenneth French's library) as faithfully as possible; anything unmatched or missing goes to industry 49 (Other). A stock that is alone in its industry gets an adjusted signal of 0 and stays eligible. Sort ascending on the adjusted signal with a deterministic tie-break (ticker name) and split with numpy.array_split into 10 groups; group 1 is long and group 10 is short. Normalise value weights within each leg so that gross exposure is exactly 2.0 (guard against floating-point excess). If fewer than 100 stocks are eligible, return zero weights. The first decision uses the first month-end with a complete month of data.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review last-week-reversal-krecetovs-2016 --match yes` (or `--match no --note "..."`)
