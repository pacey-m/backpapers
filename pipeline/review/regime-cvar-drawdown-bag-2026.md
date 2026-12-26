# Regime-Conditioned Robust CVaR and Drawdown Control (`regime-cvar-drawdown-bag-2026`)

- Outcome: **published** on 2026-12-26 (AI-generated, unverified)
- Paper: Regime-Conditioned Tail-Risk and Drawdown Control in Multi-Asset Portfolios (Rakesh Bag, 2026). https://doi.org/10.2139/ssrn.7797560
- Found by: ssrn (`doi:10.2139/ssrn.7797560`); text used: abstract only (no open full text)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The model uses only daily ETF prices (a hidden Markov regime filter and a tail-risk and drawdown optimiser), so its core idea can be tested with standard assumptions for the details the abstract omits.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: 0.652, annual return: 0.0596, annual vol: None
- Where: Abstract: RC-DRCD net Sharpe ratio and CAGR, out of sample January 2008 to November 2026, 11-ETF universe, net of 10 bps transaction costs.

## Notes from extraction to coding
Universe order matters for the projection; index IEF and TLT by name.

HMM: compute forward-backward with per-step scaling, or in log space, to avoid underflow. Add a tiny constant (1e-300) to emission likelihoods. Update the means, variances, transition matrix (with pseudo-counts) and initial distribution on every iteration. Run a final forward-backward pass with the fitted parameters to get the filtered and smoothed probabilities. If a state's total responsibility is below 1e-8, keep its previous mean and variance, and give its c(t,k) a uniform 1/N.

Feature days start once 63 returns are available. Guard against zero standard deviations before taking logs (floor at 1e-8).

Optimiser: start from equal weights projected onto the constraints. Run 500 iterations of projected subgradient ascent with step 0.05/sqrt(i) along the gradient divided by its Euclidean norm. Keep the feasible iterate with the best objective.

Projection: first project onto {0<=w<=0.3, sum w=1} by bisection on the shift. If IEF+TLT then exceeds the cap D, project the pair onto {0<=w<=0.3, sum=D} and the other nine onto {0<=w<=0.3, sum=1-D} separately. This is the exact Euclidean projection.

Robust CVaR: the function of a is convex, so use a ternary or golden-section search over [min L, max L] (about 40 steps). The subgradient with respect to w at the optimal a and q* is 20 * sum_k q*_k * sum over t with L(t)>a of c(t,k) * (-R_t).

CDaR subgradient: for each of the worst drawdown days t with running-peak index s, take -(cumR[t]-cumR[s]) and average over those days. cumR includes the initial zero row.

The objective uses annualised mu against daily CVaR and window CDaR. This is intentional; do not rescale.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review regime-cvar-drawdown-bag-2026 --match yes` (or `--match no --note "..."`)
