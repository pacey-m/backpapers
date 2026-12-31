# Daily Maximum-Sharpe Multi-Asset Portfolio with Copula Forecasts (`vine-copula-minrisk-alloc-gruber-2015`)

- Outcome: **published** on 2026-12-31 (AI-generated, unverified)
- Paper: Sequential Bayesian Model Selection of Regular Vine Copulas (Lutz Gruber, Claudia Czado, 2015). https://doi.org/10.1214/14-ba930
- Found by: openalex (`doi:10.1214/14-ba930`); text used: full text (https://arxiv.org/html/1512.00976), read in memory, references and proofs removed (5,739 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper's application is a daily, long-only, maximum-Sharpe portfolio of nine ETFs built from price-only forecasts, so it can be tested with daily closes. The regular vine copula chosen by MCMC (hours to a day per fit) is replaced by the Gaussian copula that the paper runs on the same strategy.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: 1.67, annual return: None, annual vol: None
- Where: Section 5.4, Out-of-Sample Analysis: realized annualised Sharpe ratio of the daily maximum-Sharpe portfolio with the multivariate Gaussian copula, January to June 2014, no trading costs stated. The paper's headline vine copula version reports 1.95, and the frequentist vine version 1.53.

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 5.1); our own choice: IYR in place of RTL
- Rule 2: found in the paper (Section 5 introduction)
- Rule 3: found in the paper (Section 5.2, Model Choice)
- Rule 4: found in the paper (Section 5.2, Forecasting)
- Rule 5: found in the paper (Section 5.3, Multivariate Gaussian Copula); our own choice: Gaussian copula as the traded model; correlation of normal scores as estimator; clipping of u
- Rule 6: found in the paper (Section 5 introduction); our own choice: half-yearly re-estimation on calendar half-years
- Rule 7: found in the paper (Section 5.4, Out-of-Sample Analysis); our own choice: closed-form moments instead of simulation
- Rule 8: found in the paper (Section 5.4, Out-of-Sample Analysis)
- Rule 9: found in the paper (Section 5.4, Out-of-Sample Analysis); our own choice: inclusive bounds; handling of all-negative Sharpe ratios

## Notes from extraction to coding
No scipy. Student t CDF: integrate the t density numerically on a fine symmetric grid (for example -60 to 60, step 0.001) with a cumulative trapezoid and interpolate. r converges to 24 (n = 25) within about 150 observations, so within the estimation window one table for the current r is enough if r is effectively constant. Inverse normal CDF: interpolate a table built with math.erf, or use bisection.

DLM: run the nine filters vectorised from the first return in the supplied history (at most about 700 sessions). The initial priors wash out long before the estimation window.

Estimation window: find the last index in history whose (year, half) differs from that of the decision date, then take the 252 returns ending there. If fewer than 252 returns precede it, or any ETF has missing data in the window, return no position. On the last session of June or December, the previous half-year's matrix is still used.

Optimiser (deterministic): the feasible set is w = 0.05 + x, 0 <= x_i <= 0.20, sum x = 0.55. Use projected gradient ascent with backtracking. Projection onto the capped simplex can be done by bisection on the shift. When max w'mu > 0 the problem has a single optimum region, and starting from equal weights is enough. Otherwise, also start from several corner portfolios (for example the greedy fill by each asset's mu/sigma, and by lowest variance first) and keep the best ratio. Use daily mu and Sigma; the factor sqrt(252) does not change the argmax.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review vine-copula-minrisk-alloc-gruber-2015 --match yes` (or `--match no --note "..."`)
