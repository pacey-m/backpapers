# Low-minus-High Operating Accruals Decile Spread on S&P 500 Stocks (`accruals-decile-chu-2020`)

- Outcome: **published** on 2027-01-02 (AI-generated, unverified)
- Paper: The Causal Effect of Limits to Arbitrage on Asset Pricing Anomalies (Yongqiang Chu, David A. Hirshleifer, Liang Ma, 2020). https://doi.org/10.1111/jofi.12947
- Found by: openalex (`doi:10.1111/jofi.12947#accruals-decile-long-short`); text used: full text (https://www.nber.org/papers/w24144.pdf), read in memory, references and proofs removed (6,944 characters)
- One of several strategies in this paper: Accruals decile long-short: Monthly, buy the S&P 500 decile with the lowest operating accruals over lagged assets and short the highest, using annual accounts from July of the following year and gross-return weights.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The authors define an accruals decile long-short portfolio and report its return, and every input is in the S&P 500 price and company-accounts data. It uses a signal of its own, distinct from the momentum and gross profitability entries already in the library.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 3.3, Summary of Anomaly Returns); our own choice: S&P 500 members as the universe
- Rule 2: found in the paper (Section 3.3, data timing paragraph)
- Rule 3: found in the paper (Appendix A.1, Anomaly 7: Accruals); our own choice: cash plus short_investments as the CHE equivalent
- Rule 4: our own choice: All handling of missing items and prices
- Rule 5: found in the paper (Table 1, characteristics of long and short legs); our own choice: floor(N/10) stocks per decile
- Rule 6: found in the paper (Section 3.3, portfolio weighting); our own choice: Each leg sized at 100% of NAV
- Rule 7: found in the paper (Table 2 caption); our own choice: Cash below 20 eligible stocks; fill at the next close

## Notes from extraction to coding
Pick the fiscal year by the calendar year of its period end (the target year from rule 2). If two annual periods end in that year, take the later one. The prior fiscal year is the annual record whose period end is about one year earlier (accept 300 to 430 days); otherwise drop the stock. Do not fall back to an older fiscal year when the target one is missing. Use annual records only, not quarterly ones.

If tax_payable or debt_current is present in only one of the two years, treat the missing year as zero only if that is simple; setting the whole change to zero in that case is preferable, to avoid false jumps from tagging gaps (numeric choice). For short_investments, treat a missing value as zero in its year.

Previous month-end close means the last session of the prior calendar month in the price history. Break ties in accruals by ticker name so the result is deterministic. Make sure the sum of absolute weights does not exceed 2 through floating-point rounding. The first decision can be at the end of 2016 or 2017, as the accounts reach back far enough.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review accruals-decile-chu-2020 --match yes` (or `--match no --note "..."`)
