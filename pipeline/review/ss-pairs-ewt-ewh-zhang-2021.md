# Pairs Trading with a Heteroskedastic State-Space Spread (`ss-pairs-ewt-ewh-zhang-2021`)

- Outcome: **published** on 2026-12-31 (AI-generated, unverified)
- Paper: Pairs trading with general state space models (Zhang Guang, 2021). https://doi.org/10.1080/14697688.2021.1890806
- Found by: openalex (`doi:10.1080/14697688.2021.1890806`); text used: full text (https://arxiv.org/pdf/2005.09794), read in memory, references and proofs removed (4,739 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The signal needs only daily adjusted closes of named US stocks and ETFs: a state-space spread model that can be filtered and estimated in numpy, with simulated entry thresholds. All 14 tickers the paper trades are covered.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: 1.1815, annual return: 0.1626, annual vol: None
- Where: Table A9, Mean row, Model II + Strategy C: out-of-sample (2018 to January 2019) average over the 25 large/small bank pairs. It is a mean of single-pair figures, not the Sharpe ratio of a combined portfolio.

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Abstract); our own choice: ordering of A and B within bank groups
- Rule 2: found in the paper (Section 2)
- Rule 3: found in the paper (Section 3.1); our own choice: 440-session window, yearly re-estimation, parameter constraints
- Rule 4: found in the paper (Section 3.1); our own choice: closed-form filter and initial state
- Rule 5: found in the paper (Section 3.4); our own choice: conditional shock standard deviation as the band scale
- Rule 6: found in the paper (Section 3.5); our own choice: 1,000 paths, fixed seed, cumulative return as objective
- Rule 7: found in the paper (Section 3.5, footnote 3); our own choice: conversion of the cost into spread units
- Rule 8: found in the paper (Section 3.4); our own choice: no entry if the spread jumps past the mean in one step
- Rule 9: found in the paper (Section 3.4); our own choice: closing trades at yearly re-estimation
- Rule 10: found in the paper (Section 3.2); our own choice: weight normalisation and holding weights constant from entry
- Rule 11: our own choice: equal-slice combination of all pairs and the gross exposure

## Notes from extraction to coding
Everything can be rebuilt from the history passed in, so no state is needed. On each decision date, find the last session of the previous calendar year in the history and take the 440 sessions ending there. That fits within the roughly 700-session history even in late December. If the current date is itself the last session of a year, it still belongs to that year's parameters. If fewer than 440 sessions are available, hold nothing.

Cache the yearly parameters and bands by year for speed. Then run the filter and the position state machine from the window start to today. Positions start flat on the first session of the new year, and crossings on that day may use the prior year-end values computed with the new parameters.

Estimation: use a numpy Nelder-Mead, ideally vectorised across all 47 pairs. Transform the parameters (th1 = tanh(z); s2, th2 and th3 = exp(z)). Starting values: run OLS of P_A on P_B with an intercept to get gamma; fit an AR(1) to the residual plus intercept to get th0 and th1; start th2 at the residual variance of that AR(1), s2 at 0.1*th2 and th3 at 0.05. Run a fixed number of iterations with a restart, so the result is deterministic. Scale the step sizes to each parameter.

Simulation: use np.random.RandomState with a fixed seed and the same draws for every candidate. The short side depends only on u and the long side only on l (they are never open together), so optimise each over its 25 values separately. Vectorise over paths and thresholds. Simulated x is observed directly, with no measurement noise. sd_t uses x_(t-1). Mark any trade still open at day 1,000 to the last value and charge it the cost. Ties go to the smallest |u| or |l|.

If gamma is negative, the signed formula for w_B handles it. Apply no extra filter. Skip a pair for the year only if a price is missing in its estimation window.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review ss-pairs-ewt-ewh-zhang-2021 --match yes` (or `--match no --note "..."`)
