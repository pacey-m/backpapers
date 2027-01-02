# Combined Anomaly Long-Short (Ten of Eleven Anomalies) on S&P 500 Stocks (`anomaly-combo-chu-2020`)

- Outcome: **published** on 2027-01-02 (AI-generated, unverified)
- Paper: The Causal Effect of Limits to Arbitrage on Asset Pricing Anomalies (Yongqiang Chu, David A. Hirshleifer, Liang Ma, 2020). https://doi.org/10.1111/jofi.12947
- Found by: openalex (`doi:10.1111/jofi.12947`); text used: full text (https://www.nber.org/papers/w24144.pdf), read in memory, references and proofs removed (6,944 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The authors form and report decile long-short portfolios for 11 anomalies and their combination. Ten of the 11 can be computed for S&P 500 members from prices and filed accounts; only composite equity issuance, which needs five years of returns and market values, has to be left out.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 3.2); our own choice: The minimum of 50 members with a value
- Rule 2: found in the paper (Section 3.3)
- Rule 3: found in the paper (Section 3.3); our own choice: Reading the lag as a period end at least 3 months before the decision date
- Rule 4: found in the paper (Section 3.2, Anomaly 1)
- Rule 5: found in the paper (Section 3.2, Anomaly 2); our own choice: Fallback to gross_profit and handling of missing values
- Rule 6: found in the paper (Section 3.2, Anomaly 3)
- Rule 7: found in the paper (Section 3.2, Anomaly 4); our own choice: Handling of missing values
- Rule 8: found in the paper (Section 3.2, Anomaly 5); our own choice: Fallback to net_income
- Rule 9: found in the paper (Section 3.2, Anomaly 6 and Appendix A.1); our own choice: Mapping of common and preferred equity and handling of missing values
- Rule 10: found in the paper (Section 3.2, Anomaly 7 and Appendix A.1); our own choice: Handling of missing values
- Rule 11: found in the paper (Section 3.2, Anomaly 8); our own choice: Detection of splits from the change in share counts
- Rule 12: found in the paper (Appendix A.1, Anomaly 11); our own choice: Mapping of book equity to the equity item
- Rule 13: found in the paper (Section A.1, Anomaly 10); our own choice: Variable definitions, averaging weights, windows and clipping, taken from the cited study
- Rule 14: found in the paper (Section 3.3); our own choice: Rounding of the decile size and tie-breaking
- Rule 15: found in the paper (Section 3.3)
- Rule 16: found in the paper (Appendix A.3); our own choice: Netting positions across the portfolios; averaging ten instead of eleven

## Notes from extraction to coding
^GSPC always has weight 0 and is excluded from all sorts and from the S&P 500 market-value sum. Month-end closes are the last session of each calendar month in the price window.

Momentum needs month-end closes M0 (current) through M-12: signal = M[-1]/M[-12] - 1, and the weighting return is M0/M[-1]. A stock without M0 and M[-1] cannot be weighted, so leave it out of every sort.

Annual data: the holding month is the month after the decision month. With holding month in July-December of year H, Y = H; in January-June, Y = H-1. Pick the fiscal year whose period end falls in calendar year Y-1; if none is filed, leave the stock out of the annual sorts.

Failure probability: ME at a past quarter end = current market value x adjclose(quarter end) / adjclose(today). The share price for PRICE is current market value / latest filed shares. If liabilities is missing, use assets - equity - minority_interest (also for O-score). Require four quarters of net_income and liabilities, 12 monthly excess returns and 63 daily returns.

Do not annualise quarterly net_income or pretax_income in O-score or ROA. Use natural logs; ADJ must be positive, otherwise leave the stock out. ADJ is in the same currency units as the filings. If CHIN has a zero denominator, set it to 0.

Weights of stocks that are no longer held must be returned as 0.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review anomaly-combo-chu-2020 --match yes` (or `--match no --note "..."`)
