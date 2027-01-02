# Tax Expense Momentum (`tax-expense-momentum-thomas-2011`)

- Outcome: **published** on 2027-01-02 (AI-generated, unverified)
- Paper: Tax Expense Momentum (Jacob K. Kandathil Thomas, Frank Zhang, 2011). https://doi.org/10.1111/j.1475-679x.2011.00409.x
- Found by: openalex (`doi:10.1111/j.1475-679x.2011.00409.x`); text used: full text (https://repec.som.yale.edu/icfpub/publications/2531.pdf), read in memory, references and proofs removed (4,654 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The authors sort stocks each quarter on the year-over-year change in quarterly tax expense and report a long-short decile return. The signal needs only reported tax expense, shares and assets, which we have for S&P 500 members.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 3, Sample data); our own choice: S&P 500 members instead of all Compustat/CRSP firms; decisions at month-end
- Rule 2: found in the paper (Section 3, definition of the primary explanatory variable); our own choice: Fallback share-count items when the basic count is missing
- Rule 3: found in the paper (Section 3, definition of the primary control variable); our own choice: The method for detecting splits from share counts
- Rule 4: found in the paper (Section 3, primary dependent variable; Table 4 caption); our own choice: Rounding of period ends to month-ends
- Rule 5: found in the paper (Section 4.1, portfolio approach); our own choice: Breakpoints use only filings available at the decision date
- Rule 6: found in the paper (Section 3, discussion of Table 1 Panel D); our own choice: Pooling of the monthly cohorts
- Rule 7: found in the paper (Table 3 caption); our own choice: Monthly reset to equal weights and 100% of NAV per leg

## Notes from extraction to coding
If the data give year-to-date figures or no separate fourth quarter, derive the quarter from the year-to-date or annual figure minus the earlier quarters. Do not derive per-share counts by subtraction; for a fourth quarter without its own share count, use the fiscal-year basic count.

Match q-4 by period end about one year earlier (roughly 350 to 380 days), not by position in the array, so that gaps do not misalign quarters.

For period-end rounding, a period ending on day 1-15 belongs to the previous month, otherwise to its own month.

The split adjustment applies only to the share ratio. dT equals (income_tax_q * N_(q-4) / N_q - income_tax_(q-4)) / assets_(q-4), with N_(q-4) restated.

Decile: use the percentile rank within the comparison group with ties averaged, decile = ceil(10 * rank / n). A missing income_tax is missing, never zero.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review tax-expense-momentum-thomas-2011 --match yes` (or `--match no --note "..."`)
