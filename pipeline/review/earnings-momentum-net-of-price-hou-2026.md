# Earnings Momentum Net of Price Momentum (`earnings-momentum-net-of-price-hou-2026`)

- Outcome: **published** on 2027-01-02 (AI-generated, unverified)
- Paper: A Tale of Two Anomalies: The Implications of Investor Attention for Price and Earnings Momentum (Kewei Hou, Roger K. Loh, Lin Peng, Wei Xiong, 2026). https://doi.org/10.1287/mnsc.2025.00836
- Found by: openalex (`doi:10.1287/mnsc.2025.00836#earnings-momentum-net-of-price-momentum`); text used: full text (https://www.princeton.edu/~wxiong/papers/momentum.pdf), read in memory, references and proofs removed (8,526 characters)
- One of several strategies in this paper: Earnings momentum net of price momentum: Each month, regress S&P 500 members' SUE (year-on-year change in quarterly earnings divided by the standard deviation of the last eight such changes, announced within four months) cross-sectionally on their past 12-month return skipping the latest month. Buy the top quintile of residuals and short the bottom quintile, equal-weighted and held for one month.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper defines and tests earnings momentum on earnings surprises orthogonalized to past returns, and reports its unconditional long-short spread (Table 9, Panel A). It can be computed in full from S&P 500 prices and filed quarterly earnings, and its signal differs from the price momentum entry already in the library.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 4, Data description); our own choice: S&P 500 members replace NYSE/AMEX stocks; REITs identified by SIC 6798
- Rule 2: found in the paper (Section 4, Data description, SUE definition); our own choice: Earnings item, sample standard deviation, inclusion of the current change, handling of missing quarters
- Rule 3: found in the paper (Section 4, Data description); our own choice: Filing date used in place of the announcement date
- Rule 4: found in the paper (Section 5.1, Empirical methodologies); our own choice: Exact window from month-end t-12 to t-1
- Rule 5: found in the paper (Section 5.1, Empirical methodologies)
- Rule 6: found in the paper (Section 5.1; Table 9 description)
- Rule 7: found in the paper (Section 5.1, Empirical methodologies); our own choice: Each side scaled to 100% of NAV

## Notes from extraction to coding
Match quarters by period end date, not by array position alone. The year-earlier quarter is the one ending about 365 days before (allow about 20 days). The 12 quarters used must be consecutive, with gaps of roughly 3 months. Only filings dated before the decision date are visible. The four-month freshness test is: filing date of the latest quarter >= decision date minus 4 calendar months. Month-end prices are the last session of each calendar month in the price window. Both the month-end t-12 and t-1 closes must exist. Run the regression only on stocks passing all filters, with no winsorizing. Quintile size is floor(n/5) from each end of the sorted residuals, ties broken by ticker. If fewer than 50 stocks are eligible, hold cash.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review earnings-momentum-net-of-price-hou-2026 --match yes` (or `--match no --note "..."`)
