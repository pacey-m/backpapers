# Betting Against Beta: Rank-Weighted Beta-Neutral S&P 500 Stocks (`bab-rankweighted-sp500-frazzini-2013`)

- Outcome: **published** on 2027-01-01 (AI-generated, unverified)
- Paper: Betting against beta (Andrea Frazzini, Lasse Heje Pedersen, 2014). https://doi.org/10.1016/j.jfineco.2013.10.005
- Found by: openalex (`doi:10.1016/j.jfineco.2013.10.005`); text used: full text (https://doi.org/10.3386/w16601), read in memory, references and proofs removed (13,800 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper's headline strategy, the monthly rank-weighted, beta-neutral long-short factor in US stocks, needs only daily prices. It can be tested on point-in-time S&P 500 members with SPY as the market.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: 0.75, annual return: None, annual vol: 0.115
- Where: Table III, US equities 1926-2009, rightmost column (BAB factor): annualised Sharpe ratio 0.75 and volatility 11.5%, gross of trading costs, all CRSP common stocks (NBER working paper w16601).

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section II, Data and Methodology); our own choice: S&P 500 members as the universe and SPY as the market
- Rule 2: found in the paper (Section II, Estimating Betas); our own choice: 252 sessions as one year; raw rather than excess returns
- Rule 3: found in the paper (Section II, Estimating Betas)
- Rule 4: found in the paper (Section II, Estimating Betas, equation 15)
- Rule 5: found in the paper (Section II, Constructing Betting-Against-Beta Factors); our own choice: split at the average rank; average ranks for ties
- Rule 6: found in the paper (Section II, Constructing Betting-Against-Beta Factors); our own choice: weights proportional to the distance from the average rank
- Rule 7: found in the paper (Section II, Constructing Betting-Against-Beta Factors)
- Rule 8: found in the paper (Introduction, p. 3)
- Rule 9: our own choice: gross exposure cap of 2 with proportional scaling

## Notes from extraction to coding
Use at most the last 258 closes: 252 stock returns plus 5 earlier SPY returns for the lags. Do not forward-fill missing prices. A return is valid only if both closes exist, and an observation counts only if the stock return and all six SPY returns exist. Exclude SPY from the ranked columns. Only stocks with a price on the decision date are eligible. Run the regression per stock on its valid rows (numpy lstsq; stocks with complete data can be solved together). If fewer than 100 stocks are eligible, or bL or bH is not positive, return zero weights. A stock whose rank equals the average rank gets weight 0. Guard the gross cap against floating-point excess, for example by scaling to 1.999.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review bab-rankweighted-sp500-frazzini-2013 --match yes` (or `--match no --note "..."`)
