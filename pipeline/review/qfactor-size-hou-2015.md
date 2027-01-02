# q-Factor Size Factor: Small minus Big, Balanced on Asset Growth and ROE (`qfactor-size-hou-2015`)

- Outcome: **published** on 2027-01-02 (AI-generated, unverified)
- Paper: Digesting Anomalies: An Investment Approach (Kewei Hou, Chen Xue, Lu Zhang, 2015). https://doi.org/10.1093/rfs/hhu068
- Found by: openalex (`doi:10.1093/rfs/hhu068#q-factor-size-factor`); text used: full text (https://www.nber.org/papers/w18435.pdf), read in memory, references and proofs removed (8,924 characters)
- One of several strategies in this paper: q-factor size factor: Monthly, from the same 2x3x3 sort: long the equal average of the nine small value-weighted portfolios and short the nine big ones, with size and asset growth resorted each June and ROE each month.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The authors define the size factor in full and report its return, and its signal (market equity, asset growth, ROE) can be computed from company accounts. It is only a loose copy, because the S&P 500 holds almost none of the paper's small stocks.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 2, p. 4); our own choice: SIC 6000-6999 as the definition of financials, testing book equity on the lagged quarter, and dropping companies with missing inputs; S&P 500 members as the universe.
- Rule 2: found in the paper (Section 2, p. 5); our own choice: Mapping to SEC-filed items and treating missing deferred tax or preferred stock as zero.
- Rule 3: found in the paper (Section 2, p. 5); our own choice: Median taken over eligible S&P 500 members instead of NYSE stocks; ties go to small.
- Rule 4: found in the paper (Section 2, p. 5); our own choice: Percentiles taken over eligible S&P 500 members instead of NYSE stocks.
- Rule 5: found in the paper (Section 2, p. 5); our own choice: SEC filing date instead of announcement date, the net income fallback, and S&P 500 breakpoints.
- Rule 6: found in the paper (Section 2, pp. 5-6)
- Rule 7: found in the paper (Section 2, p. 6); our own choice: Handling of empty portfolios and scaling each side to 100% of NAV.
- Rule 8: found in the paper (Section 2, p. 6); our own choice: Execution at the next session's close.

## Notes from extraction to coding
1) 'Most recent June' means the last session of June on or before the decision date. On the June month-end itself, switch to the new June and to fiscal years ending in the previous calendar year. The first decisions in early 2018 use June 2017. 2) June market value: use the June-date value if the data interface offers it. Otherwise compute market value today x (adjusted close at June month-end / adjusted close today). A member with no close at that June date is left out. 3) Fiscal years are matched by the calendar year of the period end. If two annual periods end in the same calendar year (fiscal-year change), take the later one. The 'year before' is the annual period ending about 12 months earlier (roughly 9 to 15 months); otherwise the company is left out. 4) The lagged quarter is the one ending about 3 months before the latest filed quarter (roughly 2 to 4 months); otherwise leave the company out. Never use anything filed on or after the decision date. 5) Breakpoints are computed on the same eligible set (all inputs present, non-financial, positive lagged book equity). Low group: value <= 30th percentile; high group: value > 70th percentile; middle otherwise. 6) If a company has two share classes in the index, avoid counting company market value twice if the data report it per company: split it equally between the classes. 7) Each stock falls in exactly one of the 18 cells. Make sure the sum of absolute weights does not exceed 2.0 through floating-point error (for example, scale by 0.99999). 8) If one whole side is empty, return all zeros.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review qfactor-size-hou-2015 --match yes` (or `--match no --note "..."`)
