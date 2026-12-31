# Betting Against Beta among High-Coskewness Stocks (`coskewness-mimicking-lowrisk-schneider-2020`)

- Outcome: **published** on 2026-12-31 (AI-generated, unverified)
- Paper: Low‐Risk Anomalies? (Paul Georg Schneider, Christian Wagner, Josef Zechner, 2020). https://doi.org/10.1111/jofi.12910
- Found by: openalex (`doi:10.1111/jofi.12910#betting-against-beta-among-high-coskewness-stocks`); text used: full text (https://www.econstor.eu/bitstream/10419/147147/1/871020750.pdf), read in memory, references and proofs removed (10,592 characters)
- One of several strategies in this paper: Betting against beta among high-coskewness stocks: At each month-end, independently sort S&P 500 stocks into quintiles on one-year daily Harvey-Siddique coskewness and on Frazzini-Pedersen beta. Within the highest-coskewness quintile, buy the low-beta stocks and sell the high-beta stocks, equally weighted and rebalanced monthly (Table IA.2, Panel A). The beta correlation window must be shortened from five years to fit the available price history.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper has this strategy: betting against beta within the highest-coskewness quintile of independent monthly double sorts (Internet Appendix Table IA.2, Panel A). It needs only daily prices of stocks and a market proxy, so it can be tested on point-in-time S&P 500 members.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: 0.21, annual return: None, annual vol: None
- Where: Internet Appendix Table IA.2, Panel A (betting against CAPM beta), column Coskew-P1: annualised Sharpe ratio of raw excess returns, equally weighted quintile double sort, January 1996 to August 2014 (working-paper version).

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Internet Appendix, Table IA.2 caption); our own choice: S&P 500 universe and SPY as the market
- Rule 2: found in the paper (Appendix C, Measures for coskewness); our own choice: Explicit formula, simple returns, no risk-free rate, minimum of 120 observations
- Rule 3: found in the paper (Appendix C, CAPM betas)
- Rule 4: found in the paper (Appendix C, CAPM betas); our own choice: Window limited by available history and minimum of 400 observations
- Rule 5: found in the paper (Appendix C, CAPM betas)
- Rule 6: found in the paper (Internet Appendix, Table IA.2 caption)
- Rule 7: found in the paper (Internet Appendix, Table IA.2 caption, Panel A); our own choice: Holding no position if a side is empty

## Notes from extraction to coding
Do not forward-fill missing prices. Compute a return only when both of its end prices exist, and a three-day return only when all three daily returns exist. For each stock, use SPY observations on the same dates for the regression, coskewness and correlation; SPY volatility is over the last 252 sessions. Require both a finite coskewness and a finite beta before ranking. Form quintiles by percentile rank (ties broken by ticker order) so the result is deterministic. Exclude the SPY column from the ranking and give it weight 0. Keep the sum of absolute weights at or below 2 despite floating-point rounding. Stocks that drop out of the selection get weight 0.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review coskewness-mimicking-lowrisk-schneider-2020 --match yes` (or `--match no --note "..."`)
