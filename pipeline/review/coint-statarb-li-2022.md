# Eigenportfolio Statistical Arbitrage with Factor-Neutral Optimal Weights (`coint-statarb-li-2022`)

- Outcome: **published** on 2027-01-02 (AI-generated, unverified)
- Paper: Statistical Arbitrage for Multiple Co-Integrated Stocks (T. N. Li, A. Papanicolaou, 2022). https://arxiv.org/abs/1908.02164
- Found by: arxiv (`arxiv:1908.02164`); text used: full text (https://pmc.ncbi.nlm.nih.gov/articles/PMC9171503/), read in memory, references and proofs removed (6,474 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper states and backtests a market-neutral statistical arbitrage strategy on S&P 500 stocks that needs only daily prices and SPY. Our copy has lost the equations and some parameter values (notably risk aversion), so it is a loose copy.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: 0.917, annual return: None, annual vol: 0.226
- Where: Figure 6 caption: optimal (non-myopic) market-neutral constrained portfolio, 220-day training and 15-day testing windows, out of sample 2000-11-14 to 2021-05-06, before transaction costs.

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 3.2, Parameter Estimation); our own choice: Anchor of the 15-session cycle and the daily recomputation timing
- Rule 2: found in the paper (Section 3.2, Parameter Estimation); our own choice: Rescaling the first eigenportfolio's weights to sum to 1
- Rule 3: found in the paper (Section 3.1, Eigenportfolios for Constructing Factors); our own choice: Regression with free slope, estimated within each training window
- Rule 4: found in the paper (Section 3.2, Parameter Estimation); our own choice: Spread as the cumulative sum of regression residuals
- Rule 5: found in the paper (Section 3.2, Parameter Estimation); our own choice: Constant, one lag and the critical value -3.46
- Rule 6: found in the paper (Section 3.2, Parameter Estimation); our own choice: Cash when six or fewer stocks pass, which factor neutrality forces
- Rule 7: found in the paper (Section 3.2, Parameter Estimation); our own choice: Zero drift for factors 2 to 6 and the shrinkage target
- Rule 8: found in the paper (Section 2.4, Market-Neutral Constraint); our own choice: Closed form of the matrix rebuilt from the model
- Rule 9: found in the paper (Section 3.3, Portfolio Performance); our own choice: gamma = -20 and the equation rebuilt from the model
- Rule 10: found in the paper (Section 3.3, Portfolio Performance); our own choice: Equation rebuilt from the model
- Rule 11: found in the paper (Section 3.3, Portfolio Performance); our own choice: Daily update of the spread with frozen loadings; weight formula rebuilt
- Rule 12: found in the paper (Section 3.3, Portfolio Performance); our own choice: The cap at gross exposure 2 is not in the paper and is forced by the engine; handling of dropped stocks and cash

## What a second reading of the paper found
Sent back for correction before the code was written.

- Rules scale weights down whenever gross exposure exceeds 2. The paper holds the steady-state optimal weights uncapped. By the description's own account the cap often binds, overriding how position size varies with signal strength. Use pi unscaled; cap only if the engine requires it, and say so.

## Notes from extraction to coding
Lookback: 220 returns need 221 closes, plus up to 14 sessions since the estimation date (235 closes in total).

Schedule: the estimation date is the latest session whose index, counted from the first session of the full price history, is a multiple of 15. If the function only receives a trailing window, derive the index from a fixed calendar anchor so it does not shift from day to day. Cache the estimates by estimation date, using that date's members. If there is no cache (first call mid-cycle), compute from data truncated at the estimation date.

Returns are simple daily returns. The eigen-decomposition can use np.linalg.eigh on the correlation matrix (N is about 500, T = 220). Fix the sign of the first eigenvector so the sum of its portfolio weights is positive before rescaling. The signs and scales of factors 2 to 6 do not affect the result.

ADF: regress dZ_t on [1, Z_{t-1}, dZ_{t-1}] and take the t-statistic of Z_{t-1}. This can be looped over about 500 stocks.

rho is the sample correlation of Z_t with Z_{t-1}.

Ledoit-Wolf (2004): X is the T x d matrix of demeaned residuals, S = X'X/T, mu_s = trace(S)/d, d2 = ||S - mu_s I||_F^2, b2 = min(d2, sum_t ||x_t x_t' - S||_F^2 / T^2), s = b2/d2, Sigma = 252 * (s * mu_s * I + (1 - s) * S).

Riccati: set X = -C, A0 = -M, W = -kappa * D A D (symmetrise it). Build H = [[A0, -Q], [-W, -A0']]. Take the d eigenvectors with negative real part (np.linalg.eig), split them into U1 (top) and U2 (bottom), set X = real(U2 inv(U1)), symmetrise, and C = -X. If there are not exactly d stable eigenvalues or the solve fails, hold cash for that cycle.

At the estimation date the OLS residuals sum to zero, so z = 0 there and theta carries the signal.

The first factor's weights are frozen at estimation. Its daily return after the window is the weighted stock return minus the adjustment intercept. A factor constituent missing a price on a later day counts as a zero return (or renormalise the available weights for the first factor).

Exposure: apply no scaling other than the cap. Never scale pi up towards 2, and do not normalise it.

SPY's weight is always 0.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review coint-statarb-li-2022 --match yes` (or `--match no --note "..."`)
