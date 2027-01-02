# Low-Volatility Quintile of Large US Stocks, Capitalization Weighted (`low-vol-quintile-baker-2011`)

- Outcome: **published** on 2027-01-02 (AI-generated, unverified)
- Paper: Benchmarks as Limits to Arbitrage: Understanding the Low-Volatility Anomaly (Malcolm P. Baker, Brendan O. Bradley, Jeffrey A. Wurgler, 2011). https://doi.org/10.2469/faj.v67.n1.4
- Found by: openalex (`doi:10.2469/faj.v67.n1.4`); text used: full text (https://anderson.ucla.edu/document/77984), read in memory, references and proofs removed (6,071 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper forms quintile portfolios of US stocks sorted on trailing volatility and reports their returns, and the signal and capitalization weights can be computed on S&P 500 members. The earlier equal-weighted long-short entry was not the authors' portfolio: theirs are long-only, capitalization-weighted quintiles.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: 0.38, annual return: 0.0486, annual vol: 0.1274
- Where: Table 1, Panel A (volatility sorts), Top 1,000 Stocks, Low quintile, January 1968 to December 2008. The return is the annualised arithmetic average in excess of the risk-free rate (geometric excess return 4.12%), before transaction costs.

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 'The Low-Risk Anomaly', p. 2); our own choice: S&P 500 members stand in for the paper's top 1,000 CRSP stocks.
- Rule 2: found in the paper (Figure 1 notes, p. 3)
- Rule 3: found in the paper (Figure 1 notes, p. 3); our own choice: Sample estimator, raw returns, and leaving out stocks without a market value.
- Rule 4: found in the paper (Section 'The Low-Risk Anomaly', p. 2); our own choice: Rounding the quintile size down.
- Rule 5: found in the paper (Figure 1 notes, p. 3)
- Rule 6: found in the paper (Figure 1 notes, p. 3); our own choice: Holding cash if no stock is eligible.

## Notes from extraction to coding
Use instruments ["SP500_ACCOUNTS"] for the point-in-time members and their market values. Do not require a 60-month history: request all available daily history (or at least 61 month-ends) and require only 24 non-missing monthly returns, so the backtest starts in early 2018. A monthly return is missing if either month-end close is missing; do not forward-fill across months. The window is the last 60 calendar-month returns ending at the decision month. Only members on the decision date with a valid close that day are eligible. Break volatility ties by ticker name for determinism. Number selected = eligible // 5. Normalise market values over the selected names only.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review low-vol-quintile-baker-2011 --match yes` (or `--match no --note "..."`)
