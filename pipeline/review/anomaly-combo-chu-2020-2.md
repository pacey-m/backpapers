# Eleven-Anomaly Combined Decile Long-Short on S&P 500 Stocks (`anomaly-combo-chu-2020-2`)

- Outcome: **published** on 2027-01-02 (AI-generated, unverified)
- Paper: The Causal Effect of Limits to Arbitrage on Asset Pricing Anomalies (Yongqiang Chu, David A. Hirshleifer, Liang Ma, 2020). https://doi.org/10.1111/jofi.12947
- Found by: openalex (`doi:10.1111/jofi.12947`); text used: full text (https://www.nber.org/papers/w24144.pdf), read in memory, references and proofs removed (6,944 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper forms decile long-short portfolios for 11 anomalies and reports their returns one by one and combined, and all 11 signals can be built from S&P 500 prices and SEC-filed accounts. The old entry (four price-based scores, quintiles) does not match the paper.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 3.3); our own choice: S&P 500 members as the universe; monthly rebalance date at the last session
- Rule 2: found in the paper (Section 3.3)
- Rule 3: found in the paper (Section 3.3)
- Rule 4: found in the paper (Section 3.3)
- Rule 5: found in the paper (Section 3.3); our own choice: reading the one-quarter lag as a period end at least three months old
- Rule 6: found in the paper (Section 3.2, Anomaly 1)
- Rule 7: found in the paper (Section 3.2, Anomaly 2); our own choice: gross_profit fallback when cogs is missing
- Rule 8: found in the paper (Section 3.2, Anomaly 3)
- Rule 9: found in the paper (Section 3.2, Anomaly 4); our own choice: missing inventory counted as 0
- Rule 10: found in the paper (Section 3.2, Anomaly 5); our own choice: net_income fallback
- Rule 11: found in the paper (Section 3.2, Anomaly 6 and Appendix A.1); our own choice: treatment of missing items
- Rule 12: found in the paper (Section 3.2, Anomaly 7 and Appendix A.1); our own choice: treatment of missing items
- Rule 13: found in the paper (Section 3.2, Anomaly 8); our own choice: inferring splits from share ratios
- Rule 14: found in the paper (Section 3.2, Anomaly 9); our own choice: approximation by split-adjusted share growth less dividends
- Rule 15: found in the paper (Section 3.2, Anomaly 10 and Appendix A.1); our own choice: variable definitions taken from the cited study, past market equity approximation, percentile cut
- Rule 16: found in the paper (Section 3.2, Anomaly 11 and Appendix A.1); our own choice: treatment of missing items
- Rule 17: found in the paper (Appendix A.3); our own choice: netting positions across signals and the 50-stock minimum

## Notes from extraction to coding
Month-end closes come from the daily price frame. The first decisions that can be used are for 2018; do not shorten any window to start earlier.

Deciles: rank valid values with ties broken by ticker order, and take the floor(n/10) highest and lowest. Gross-return weights use only stocks with both month-end closes; a stock missing them is left out of the decile before scaling.

Annual fiscal year selection: if the decision month is June or later, Y = decision year - 1, otherwise Y = decision year - 2. Take the fiscal year whose period end falls in calendar year Y (the latest one if two do) and the one before it.

If liabilities is missing, use assets - equity - minority_interest (our choice, for failure probability, O-score).

Equity item: the rules assume it includes preferred stock. If the data's equity excludes preferred, also subtract preferred in operating liabilities for net operating assets.

Shares: check whether the data's shares are already split-adjusted across fiscal years. If so, the split heuristic should not be applied. Use the absolute value of dividends.

Share price for PRICE = market value / latest filed shares.

The S&P 500 return in EXRET and the total market value in RSIZE are the same for all stocks on a date, so they do not change the ranking. The code may omit them, since no index ticker is in the universe.

If a quarter needed for NIMTAAVG is missing, renormalise the weights over the available quarters, requiring at least the latest one. Past quarter market equity = current market value x adj close at the quarter end / adj close today; use current market value if no price exists that far back.

FUTL and the income items are single-quarter flows, not year-to-date.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review anomaly-combo-chu-2020-2 --match yes` (or `--match no --note "..."`)
