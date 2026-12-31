# Bitcoin Hedged with Ethereum Using DCC-GARCH Hedge Ratios (`crypto-dcc-hedge-yousaf-2020`)

- Outcome: **failed** on 2026-12-31 (AI-generated, unverified)
- Paper: The COVID-19 outbreak and high frequency information transmission between major cryptocurrencies: Evidence from the VAR-DCC-GARCH approach (Imran Yousaf, Shoaib Ali, 2020). https://doi.org/10.1016/j.bir.2020.10.003
- Found by: openalex (`doi:10.1016/j.bir.2020.10.003#rolling-hedge-ratio-eth-vs-btc-spread`); text used: full text (https://pmc.ncbi.nlm.nih.gov/articles/PMC7550079/), read in memory, references and proofs removed (6,750 characters)
- One of several strategies in this paper: Rolling hedge-ratio ETH vs BTC spread: Daily (UTC) rebalance: long ETH-USD and short BTC-USD with weight equal to the rolling 30-day minimum-variance hedge ratio (cov/var of daily returns, capped at 1), tilted toward the coin with the better last-7-day return. This is a market-neutral relative-value test of the paper's hedge-ratio analysis.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper defines a time-varying hedged position (long one coin, short a VAR-DCC-GARCH hedge ratio of another), which can be tested on hourly BTC, ETH and LTC data. The 7-day momentum tilt and 30-day rolling covariance in the earlier description are not the authors' and are dropped.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 3.1, Data); our own choice: Log returns and Coinbase bars
- Rule 2: found in the paper (Section 3.1, Data); our own choice: Trailing 365-day window re-estimated monthly
- Rule 3: found in the paper (Section 2.1); our own choice: Least-squares estimation
- Rule 4: found in the paper (Section 4.1 and Table 4); our own choice: Linear form inferred from the Table 4 terms; positive floor on the variances
- Rule 5: found in the paper (Section 2.1)
- Rule 6: found in the paper (Section 2.2); our own choice: One-step-ahead forecast at each decision
- Rule 7: found in the paper (Section 4.2); our own choice: Limit of beta to 0-1
- Rule 8: found in the paper (Section 2.1); our own choice: Hourly rebalancing schedule

## What a second reading of the paper found
Sent back for correction before the code was written.

- The rules take the other coins' lagged variances from separate univariate GARCH(1,1) fits, only to simplify estimation. The paper estimates one three-coin VAR-DCC-GARCH system with volatility spillovers. Lagged h_j should come from the system's own variance recursion, with the three variance equations estimated jointly. This changes beta and hence the ETH short. (the paper: "we use the multivariate VAR-DCC-GARCH model stated in equations (1)–(6)")

## Notes from extraction to coding
Use intraday mode with 60-minute bars and 24 decision times: "01:00" to "23:00" plus "close".

The history must reach at least 365 + 31 days back. If less is available (at least 180 days), estimate on what exists. With less than that, hold no position.

Cache the monthly parameters keyed by (year, month). The cached values must depend only on data before the month start, so that results are identical with or without the cache. Do not warm-start from the previous month's fit. The filtered state may be cached and updated incrementally, with the same result as a full recomputation from the window start.

Numerics: only numpy, pandas and math are available. The variance step has 21 parameters fitted jointly, because each h_i depends on the lagged h of all three coins. Write a small deterministic BFGS (the paper uses BFGS) with a fixed iteration cap. For speed, compute the finite-difference gradient by running the variance recursion once over time for a batch of parameter vectors held in one numpy array, instead of looping over the parameters. Scale returns by 100 before fitting.

Starting values: fit a univariate GARCH(1,1) per coin only to initialise the joint optimisation (own a near 0.08, own b near 0.90, constants by variance targeting, cross terms 0). The final h values must all come from the joint system.

Constraints: own a_ii and b_ii non-negative. Reject (large penalty) parameter vectors where the spectral radius of the 3x3 matrix A + B is 1 or more. Floor h_i(t) at 1e-4 of that coin's sample residual variance, inside the recursion, so that the floored value is the one carried forward.

DCC starting values are 0.03 and 0.95. Initialise h with the sample residual variance and Q with Qbar. Treat missing hourly bars by forward-filling the price (zero return). The forecast for the next hour uses the residual of the latest completed bar.

LTC-USD weight is always 0.

## Validation
- Code attempts: 2 (passed on the first try: no)
- Attempt 1 failed: data_coverage: lookback 9600 60Min bars needs 8856 more bars before 2017-12-01 (intraday data starts 2017-12-01)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review crypto-dcc-hedge-yousaf-2020 --match yes` (or `--match no --note "..."`)
