# Accrual Factor (CMA): Long Low-Accrual, Short High-Accrual Stocks (`accrual-factor-mispricing-hirshleifer-2011`)

- Outcome: **published** on 2027-01-02 (AI-generated, unverified)
- Paper: The Accrual Anomaly: Risk or Mispricing? (David A. Hirshleifer, Kewei Hou, Siew Hong Teoh, 2012). https://doi.org/10.1287/mnsc.1100.1289
- Found by: openalex (`doi:10.1287/mnsc.1100.1289`); text used: full text (https://mpra.ub.uni-muenchen.de/5173/1/MPRA_paper_5173.pdf), read in memory, references and proofs removed (4,904 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The authors build and report a fully specified long-short accrual portfolio (CMA), and its signal can be computed from the S&P 500 members' filed accounts and prices. It is tested on a large-cap subset of their US stock universe, so confidence is medium.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 2, p. 8 (CMA construction)); our own choice: Monthly decision dates, use of current index members, and rebuilding June market value from price changes.
- Rule 2: found in the paper (Section 2, pp. 6-7, equation (2)); our own choice: Mapping to filed items and treatment of missing values.
- Rule 3: found in the paper (Section 2, p. 8)
- Rule 4: found in the paper (Section 2, p. 8); our own choice: S&P 500 median instead of NYSE median; a stock exactly at the median counts as Big.
- Rule 5: found in the paper (Section 2, p. 8); our own choice: S&P 500 breakpoints instead of NYSE; handling of ties at the breakpoints.
- Rule 6: found in the paper (Section 2, p. 8); our own choice: Market value on each month-end decision date as the weight.
- Rule 7: found in the paper (Section 2, p. 8); our own choice: Holding nothing if a portfolio is empty.

## Notes from extraction to coding
- Make the function stateless. At every month-end, rebuild the June sort from F, using only filings with filing date before F, so the first decisions in 2018 use the June 2017 formation.
- F is the last session in the price index that falls in the latest June on or before the decision date. A decision date counts as its own F when it is the June month-end.
- Pick the annual record whose period end falls in calendar year t-1. If there are two (a fiscal year change), take the later one. The prior year is the annual record immediately before it; require its period end to be roughly 9 to 15 months earlier.
- The market value must be positive. Use the forward-filled last close for a stock with a missing print at F or today, and leave it out if there is none.
- Financial firms usually lack current assets and liabilities and drop out on their own. Do not add an explicit sector filter.
- Gross exposure is exactly 2.0. Guard against floating-point overshoot of the limit, for example by scaling by 0.9999.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review accrual-factor-mispricing-hirshleifer-2011 --match yes` (or `--match no --note "..."`)
