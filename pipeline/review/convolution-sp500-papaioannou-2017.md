# S&P 500 Futures Timing from Cross-Asset Return Signals (`convolution-sp500-papaioannou-2017`)

- Outcome: **published** on 2027-01-02 (AI-generated, unverified)
- Paper: S&P500 Forecasting and Trading using Convolution Analysis of Major Asset Classes (Panagiotis Papaioannou, Thomas Dionysopoulos, Dietmar Janetzko, Constantinos Siettos, 2017). https://arxiv.org/abs/1612.04370
- Found by: arxiv (`arxiv:1612.04370`); text used: full text (https://arxiv.org/pdf/1612.04370), read in memory, references and proofs removed (7,980 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper states and tests a daily long/short rule on E-mini S&P 500 futures built from signs of moving-averaged returns of futures and currencies. The signal can be computed from our data, but only about half of the forecasting markets are available, so it is a loose copy.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: 0.67, annual return: None, annual vol: None
- Where: Table 1, row 42 forecasters, column EMA(3); sample January 2000 to December 2014; trading costs are not mentioned.

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 2.4, Trading Simulations)
- Rule 2: found in the paper (Section 2.2, Dataset); our own choice: The subset of series available, and building currency crosses from CME futures
- Rule 3: found in the paper (Section 2.3, Data Analysis); our own choice: EMA smoothing convention (span 3, recursive)
- Rule 4: found in the paper (Section 2.4, Trading Simulations, step 2)
- Rule 5: found in the paper (Section 2.4, paragraph after step 4); our own choice: Minimum of 252 observations, reversal at any negative Sharpe ratio, and history starting where our data start
- Rule 6: found in the paper (Section 3, Results, Figure 8 discussion)
- Rule 7: found in the paper (Section 2.4, step 4); our own choice: 60-session volatility window and the clip at plus or minus 2

## What a second reading of the paper found
Sent back for correction before the code was written.

- Rules take 10 forecasters with a 3-day EMA only because it is listed first. The paper's headline approach uses the whole asset set, and its best Table 1 result is all assets with EMA 25 (0.90). Use all 21 available series, each oriented by its Sharpe sign, with a 25-day EMA. (the paper: "convolution computations of 42 of the most liquid Futures contracts")

## Notes from extraction to coding
Use all history so far (expanding window). Compute everything vectorised over the available history: returns, s_i, x_i = s_i.shift(1) * r_ES, expanding mean and std of x_i (min_periods=252), o_i = sign of that mean where the std is positive, c(u) = mean over the series with a valid o_i of o_i(u) * s_i(u), y(u) = c(u-1) * r_ES(u), and the 60-session rolling std of y (require all 60 values).

Log returns are log(P_t / P_{t-1}). Treat a non-positive or missing price as a missing return; the signal for that series is then 0 on that day, and the observation is left out of its track record. EMA: pandas ewm(span=3, adjust=False). Series whose signal is 0 still count in the denominator of the average. If no series has a valid orientation, c is NaN and the weight is 0. ES=F itself is one of the 21 forecasters.

Only ES=F gets a non-zero weight. The 1% volatility target gives small weights, which is intended.

The publication year is set to 2017, the later candidate: the arXiv version is from December 2016, and a 2017 proceedings publication is believed to exist but was not verified.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review convolution-sp500-papaioannou-2017 --match yes` (or `--match no --note "..."`)
