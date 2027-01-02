# Low-Volatility Quintile of Large US Stocks, Cap-Weighted (`lowvol-baker-2011`)

- Outcome: **failed** on 2027-01-02 (AI-generated, unverified)
- Paper: Benchmarks as Limits to Arbitrage: Understanding the Low-Volatility Anomaly (Malcolm P. Baker, Brendan O. Bradley, Jeffrey A. Wurgler, 2011). https://doi.org/10.2469/faj.v67.n1.4
- Found by: openalex (`doi:10.2469/faj.v67.n1.4`); text used: full text (https://anderson.ucla.edu/document/77984), read in memory, references and proofs removed (6,071 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper forms monthly volatility quintiles, cap-weighted, and reports what each earned. The lowest-volatility quintile of large caps can be rebuilt on S&P 500 members with market values, with a shorter volatility window forced by the price history.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: 0.38, annual return: None, annual vol: 0.1274
- Where: Table 1, Panel A (volatility sorts), Top 1,000 Stocks, Low quintile, p. 9: January 1968-December 2008, no transaction costs. The paper gives only returns in excess of the risk-free rate (average 4.86%, geometric 4.12%), so no total annual return is entered.

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (The Low-Risk Anomaly, p. 2); our own choice: S&P 500 members as a stand-in for the top 1,000 stocks.
- Rule 2: found in the paper (Figure 1 notes, p. 3); our own choice: Sample standard deviation of total returns; window shortened by the data.
- Rule 3: found in the paper (Figure 1 notes, p. 3); our own choice: Requiring a current price and a positive market value.
- Rule 4: found in the paper (Figure 1 notes, p. 3); our own choice: Rounding of the group size.
- Rule 5: found in the paper (Figure 1 notes, p. 3)
- Rule 6: found in the paper (Figure 1 notes, p. 3)

## Notes from extraction to coding
Month-end prices are the last row of each calendar month in the window; the decision date is the current month's end. Do not forward-fill across missing months: a monthly return exists only if both month-end prices exist. Use all available monthly returns up to the latest 60, and require at least 24. Use only members on the decision date, with the market value supplied by the accounts data. Break volatility ties by ticker name so the result is deterministic. Group size is int(n/5 + 0.5). Return zero weights (not 'no change') when nothing is eligible. If two share classes of one company are both members, use the market values as supplied.

## Validation
- Code attempts: 2 (passed on the first try: no)
- Attempt 1 failed: data_coverage: SP500_ACCOUNTS prices start 2016-01-04 (Alpaca's free history); lookback 700 reaches back further, so use a lookback of at most 502

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review lowvol-baker-2011 --match yes` (or `--match no --note "..."`)
