# Total Accruals Decile Spread: Low Minus High Accruals (`total-accruals-spread-hou-2015`)

- Outcome: **published** on 2027-01-02 (AI-generated, unverified)
- Paper: Digesting Anomalies: An Investment Approach (Kewei Hou, Chen Xue, Lu Zhang, 2015). https://doi.org/10.1093/rfs/hhu068
- Found by: openalex (`doi:10.1093/rfs/hhu068#total-accruals-decile-spread`); text used: full text (https://www.nber.org/papers/w18435.pdf), read in memory, references and proofs removed (8,924 characters)
- One of several strategies in this paper: Total Accruals Decile Spread: Each June, buy the lowest and short the highest value-weighted decile of US stocks by total accruals (change in noncash working capital minus depreciation, over average total assets) for the prior fiscal year, and hold for one year.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper forms value-weighted total-accrual deciles, reports the high-minus-low spread, and defines the signal from annual accounting items that SEC filings of S&P 500 members provide. The signal differs from the momentum, earnings-surprise and factor entries already in the library.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 2, sample description); our own choice: Applying it to S&P 500 members at formation; SIC 6000-6999 as the definition of financials; the annual book equity mapping and leaving out missing or zero book equity.
- Rule 2: found in the paper (Section 3.1, Total Accruals); our own choice: Treatment of missing short_investments, debt_current and tax_payable, and the mapping to SEC items.
- Rule 3: found in the paper (Section 3.1, Total Accruals)
- Rule 4: found in the paper (Section 3.1, Total Accruals); our own choice: Breakpoints from eligible S&P 500 members instead of NYSE stocks; using only filings made before the formation date.
- Rule 5: found in the paper (Section 3.1, Total Accruals, Table 8); our own choice: Holding the spread as long low accruals and short high accruals.
- Rule 6: found in the paper (Table 8 caption); our own choice: Sizing each leg at 100% of NAV.
- Rule 7: found in the paper (Table 8 caption); our own choice: Monthly reset to market-value weights, dropping names that leave the index, and execution at the next close.

## Notes from extraction to coding
For a decision at month-end in calendar month m of year Y, the formation year is t = Y if m >= 6, otherwise Y-1. The signal uses the fiscal year whose period end falls in calendar year t-1, and the prior fiscal year is the one ending about 12 months earlier (accept a gap of roughly 300-430 days, otherwise leave the company out). Form the selection at the June month-end and keep it. If there is no stored selection (first decision of a run, for example late 2017), rebuild it from the fiscal years for the current formation year, using only filings dated before the last session of June t and the members available. Deciles: rank ascending on the signal with a deterministic tie-break by ticker; decile 1 is long, decile 10 short. A company without a positive market value cannot be weighted and is left out. If fewer than 50 companies are eligible, hold cash. Return new weights at every month-end so that value weights are refreshed.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review total-accruals-spread-hou-2015 --match yes` (or `--match no --note "..."`)
