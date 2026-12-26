# Tail-Risk Optimised Energy Stocks, Hedged with the Sector (`evt-cvar-energy-karmakar-2023`)

- Outcome: **published** on 2026-12-26 (AI-generated, unverified)
- Paper: Downside Risk and Portfolio Optimization of Energy Stocks: A Study on the Extreme Value Theory and the Vine Copula Approach (Madhusudan Karmakar, Samit Paul, 2023). https://doi.org/10.5547/01956574.44.2.mkar
- Found by: openalex (`doi:10.5547/01956574.44.2.mkar`); text used: abstract only (no open full text)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The abstract describes a tail-risk (GARCH-EVT plus dependence model) portfolio optimisation of US energy stocks, which needs only daily prices. Unstated details and the vine copula are replaced by documented, simpler choices, so this is a low-confidence proxy.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
- Selection: compute returns without forward-filling across missing prices. Require all 501 closes non-missing and positive. Break correlation ties by ticker name. Never select XLE as a stock.
- AR(1): regress r_t on r_(t-1). This gives 499 residuals, so n = 499 scenarios in practice (use n for the rank/(n+1) probabilities and take k = round(0.10*n) tail points per side).
- GARCH: vectorise the recursion over the whole (alpha, beta) grid. omega = (1 - alpha - beta) * sample variance. The one-step forecast uses the last residual and the last variance.
- GPD with PWM (Hosking-Wallis): for exceedances y sorted ascending (j = 1..k), b0 = mean(y) and a1 = mean(((k - j)/(k - 1)) * y). Then xi = 2 - b0/(b0 - 2*a1) and beta = 2*b0*a1/(b0 - 2*a1). Clip xi to [-0.5, 0.5]. If beta <= 0 or is not finite, keep the empirical values.
- Upper tail quantile for p > 0.9: u_hi + beta/xi * (((1-p)/0.10)^(-xi) - 1), using the log form when |xi| < 1e-6. The lower tail is the mirror image. The threshold is the (k+1)-th most extreme residual.
- Scenario rows must stay aligned by date across stocks.
- CVaR minimisation: deterministic projected subgradient on the simplex. Start at equal weights and run 2000 iterations with step 0.05/sqrt(iteration), normalising the subgradient to unit length. The tail is the worst ceil(0.05*n) scenarios. Keep the best weights found.
- Make sure the sum of absolute weights does not exceed 2 through rounding (renormalise the stock weights to sum to exactly 1 or a hair below).

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review evt-cvar-energy-karmakar-2023 --match yes` (or `--match no --note "..."`)
