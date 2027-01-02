# Risk Parity with a 10-Month Trend Filter: Equities, Government Bonds, Commodities and REITs (`trend-risk-parity-moss-2015`)

- Outcome: **published** on 2027-01-02 (AI-generated, unverified)
- Paper: Trend Following and Momentum Strategies for Global REITs (Alex Moss, Andrew Clare, Steve Thomas, James Seaton, 2015). https://doi.org/10.1080/10835547.2015.12089969
- Found by: openalex (`doi:10.1080/10835547.2015.12089969#multi-asset-trend-following-with-risk-parity`); text used: full text (https://openaccess.city.ac.uk/id/eprint/17845/1/global%20reits.pdf), read in memory
- One of several strategies in this paper: Multi-asset trend following with risk parity: Monthly, hold developed equities, global government bonds, commodities and global REITs (ETF proxies) at inverse 12-month volatility weights. Any asset below its 10-month moving average has its share moved to Treasury bills (Exhibit 2, panel C).
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper defines this portfolio (inverse-volatility weights with a 10-month moving-average filter into Treasury bills) and reports its results in Exhibit 2, panel C, and ETFs on the same asset classes cover it. Its signal and instruments differ from the country REIT momentum entry.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: 0.71, annual return: 0.0693, annual vol: 0.0572
- Where: Exhibit 2, panel C, column E/B/C/R: trend-following risk-parity portfolio of equities, bonds, commodities and REITs, 1991-2014, before transaction costs.

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Data section, p. 3); our own choice: ETF stand-ins and the 40/60 GOVT/BWX bond composite
- Rule 2: found in the paper (Methodology and Results, Basic Portfolios, pp. 8-9); our own choice: Use of 12 monthly returns for the one-year window
- Rule 3: found in the paper (Methodology and Results, Basic Portfolios, p. 8); our own choice: Volatility of the unfiltered asset in the trend-following version
- Rule 4: found in the paper (Trend Following Portfolios, p. 9)
- Rule 5: found in the paper (Trend Following Portfolios, p. 9)
- Rule 6: found in the paper (Basic Portfolios, p. 9); our own choice: Staying in cash until 13 month-end values exist

## Notes from extraction to coding
Month-end value = the adjusted close on the last session of each month up to and including the decision date. Build the bond composite from month-end returns of GOVT and BWX (index_t = index_{t-1} * (1 + 0.4*r_GOVT + 0.6*r_BWX)); its starting level is irrelevant. Volatility needs 13 month-end values (12 returns); use the sample standard deviation (ddof=1), no annualisation needed. The 10-month average uses 10 month-end values including the current one. A value exactly equal to its average counts as a downtrend. BIL's weight is the sum of the risk-parity weights of all sleeves in a downtrend, so total weights are always 1.0. If any of the four sleeves lacks 13 month-end values or has zero or NaN volatility, return all zeros.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review trend-risk-parity-moss-2015 --match yes` (or `--match no --note "..."`)
