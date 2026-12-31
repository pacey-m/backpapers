# Volatility-Managed Stock Momentum (Mean-Variance Mix) (`volmom-demiguel-2024`)

- Outcome: **published** on 2026-12-31 (AI-generated, unverified)
- Paper: A Multifactor Perspective on Volatility‐Managed Portfolios (Victor DeMiguel, Alberto Martín-Utrera, Raman Uppal, 2024). https://doi.org/10.1111/jofi.13395
- Found by: openalex (`doi:10.1111/jofi.13395#volatility-managed-stock-momentum`); text used: full text (https://lbsresearch.london.edu/id/eprint/3716/1/The%20Journal%20of%20Finance%20-%202024%20-%20DeMIGUEL%20-%20A%20Multifactor%20Perspective%20on%20Volatility%E2%80%90Managed%20Portfolios.pdf), read in memory, references and proofs removed (7,689 characters)
- One of several strategies in this paper: Volatility-managed stock momentum: On S&P 500 members, form a winners-minus-losers portfolio (12-month return skipping the latest month) and combine it with its copy scaled by the inverse of last month's realised variance, using mean-variance weights. Rebalanced monthly.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper studies this strategy as its volatility-managed individual-factor portfolio for momentum (UMD): a mean-variance mix of the factor and its inverse-variance-scaled copy, net of costs. It can be rebuilt from daily prices of S&P 500 members, though with a much shorter estimation window.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: 0.209, annual return: None, annual vol: None
- Where: Table I, Panel E, UMD column, SR(rk, rσk): volatility-managed momentum, out of sample 1977-2020, net of costs with trading diversification (p. 13). The unmanaged UMD Sharpe ratio there is 0.114.

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Appendix, Factor Definitions)
- Rule 2: found in the paper (Appendix, item (vi) Momentum); our own choice: 30/70 breakpoints, equal weights, no size sort
- Rule 3: found in the paper (Section I.A); our own choice: buy-and-hold within the month, rebuilt from current members' price history
- Rule 4: found in the paper (Section I.B, equation (1))
- Rule 5: found in the paper (Section I.C); our own choice: flat 5 bp cost per unit traded
- Rule 6: found in the paper (Footnote 7); our own choice: minimum of 9 months, window limited to supplied history, non-negativity applied to the single factor
- Rule 7: found in the paper (Section I.B); our own choice: cap of 1 per leg

## Notes from extraction to coding
Month-end closes are the last session of each calendar month in the supplied frame. The decision date is the current month-end.

Ranking and legs: use n = floor(0.3 * number of eligible stocks) per leg, and break ties deterministically by ticker.

Buy-and-hold leg value on day d is the mean over the leg's stocks of P_d / P_formation. Forward-fill a stock's price inside the holding month if it goes missing. The leg's daily return is V_d / V_(d-1) - 1, and the month return is V_end - 1. The drifted stock weight in the trade calculation is x_i(s) * (1 + r_i), without renormalising.

Alignment: a usable observation s needs x(s-1) (for v(s)), x(s) and f(s+1), with s+1 <= t. The mean and variance use these observations (ddof=1). Compute c on the same observations. The cost term averages the trades between consecutive observations s -> s+1, including the trade into x(t) using v(t).

Optimisation: the objective is concave in (a, b), because it has linear terms, a convex cost and a quadratic penalty. To keep it numerically stable, optimise over a and bb = b*c*mean(1/v), so that both variables are on a similar scale. Use a deterministic iterative grid search over [0, 10] x [0, 10], refining several times, or nested ternary search.

Use all the history supplied (up to about 700 sessions). Do not require more than about 500 sessions, so that trading can start in early 2018.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review volmom-demiguel-2024 --match yes` (or `--match no --note "..."`)
