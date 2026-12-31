# Multi-Asset Trend Following with Risk Parity Weights (incl. Global REITs) (`reit-trend-momentum-moss-2015`)

- Outcome: **published** on 2026-12-31 (AI-generated, unverified)
- Paper: Trend Following and Momentum Strategies for Global REITs (Alex Moss, Andrew Clare, Steve Thomas, James Seaton, 2015). https://doi.org/10.1080/10835547.2015.12089969
- Found by: openalex (`doi:10.1080/10835547.2015.12089969#multi-asset-trend-following-with-risk-parity`); text used: full text (https://openaccess.city.ac.uk/id/eprint/17845/1/global%20reits.pdf), read in memory
- One of several strategies in this paper: Multi-asset trend following with risk parity: Monthly, hold developed equities, global government bonds, commodities and global REITs (ETF proxies) at inverse 12-month volatility weights. Any asset below its 10-month moving average has its share moved to Treasury bills (Exhibit 2, panel C).
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper defines a trend-following risk-parity portfolio of equities, bonds, commodities and global REITs (Exhibit 2, panel C). It needs only monthly prices, which liquid ETF proxies provide.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: 0.71, annual return: 0.0693, annual vol: 0.0572
- Where: Exhibit 2, Panel C (trend following risk parity portfolios), column E/B/C/R; index data 1991-2014 in US dollars, before transaction costs.

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Data section); our own choice: ETF proxies, including the 40/60 IEF/BWX bond mix
- Rule 2: found in the paper (Trend Following Portfolios section); our own choice: Construction of the bond composite series
- Rule 3: found in the paper (Basic Portfolios section, risk parity paragraph); our own choice: Sample standard deviation of 12 monthly returns
- Rule 4: found in the paper (Basic Portfolios section, risk parity paragraph); our own choice: Volatility taken from the unfiltered asset returns
- Rule 5: found in the paper (Trend Following Portfolios section); our own choice: Average of the current and nine previous month-end levels
- Rule 6: found in the paper (Trend Following Portfolios section); our own choice: A level exactly at the average counts as a downtrend; BIL stands for Treasury bills
- Rule 7: found in the paper (Trend Following Portfolios section); our own choice: Holding the weights unchanged between month-ends

## Notes from extraction to coding
Take the last close of each month up to and including the decision date. Twelve monthly returns need 13 month-end prices; until all sleeves have 13, hold nothing (or BIL). Build the bond composite from the IEF and BWX month-end returns over the available window, and use that same series for both the volatility and the moving average. Use ddof=1 for the standard deviation. BIL's weight is the sum of the weights of all sleeves that are out of trend. BIL is never part of the volatility or trend calculations.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review reit-trend-momentum-moss-2015 --match yes` (or `--match no --note "..."`)
