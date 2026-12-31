# Volatility-Conditional Market and Momentum Factor Portfolio on Futures (`condmv-futures-demiguel-2024`)

- Outcome: **published** on 2026-12-31 (AI-generated, unverified)
- Paper: A Multifactor Perspective on Volatility‐Managed Portfolios (Victor DeMiguel, Alberto Martín-Utrera, Raman Uppal, 2024). https://doi.org/10.1111/jofi.13395
- Found by: openalex (`doi:10.1111/jofi.13395#conditional-multifactor-volatility-timing-on-futures-factors`); text used: full text (https://lbsresearch.london.edu/id/eprint/3716/1/The%20Journal%20of%20Finance%20-%202024%20-%20DeMIGUEL%20-%20A%20Multifactor%20Perspective%20on%20Volatility%E2%80%90Managed%20Portfolios.pdf), read in memory, references and proofs removed (7,689 characters)
- One of several strategies in this paper: Conditional multifactor volatility timing on futures factors: Apply the same cost-aware weights, linear in inverse realised volatility, to monthly long-short factors built from futures (time-series momentum, cross-sectional momentum and carry across ES=F, NQ=F, ZN=F, ZB=F, CL=F, NG=F, GC=F, HG=F, ZC=F, ZS=F, 6E=F, 6J=F, 6B=F, 6A=F). Rebalanced monthly.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper only tests equity factors, but its conditional multifactor rule can be applied unchanged to futures, using the two of its nine factors (market and momentum) that can sensibly be built from futures prices. The estimation window is much shorter than the authors', so this is a loose test.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: 1.062, annual return: 0.477, annual vol: 0.449
- Where: Table II, column CMV, p. 18: conditional mean-variance portfolio of nine US equity factors, out of sample 1977-2020, net of transaction costs with trading diversification. This is not the futures version tested here.

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section I.B, p. 7); our own choice: Futures instruments, month-end price indices from back-adjusted futures, and the history length.
- Rule 2: found in the paper (Appendix, item (i), p. 31); our own choice: ES=F as the market proxy.
- Rule 3: found in the paper (Appendix, item (vi), p. 31); our own choice: Futures universe, 30% breakpoints, equal weights within legs and no size sort. The month -12 to -2 formation window is the paper's.
- Rule 4: found in the paper (Section I.B, p. 8); our own choice: ES=F daily returns as the market returns.
- Rule 5: found in the paper (Section I.B, p. 8)
- Rule 6: found in the paper (Section I.A, p. 6); our own choice: Rolling history limited by the engine and a minimum of 12 observations.
- Rule 7: found in the paper (Section I.B, pp. 8-9)
- Rule 8: found in the paper (Section I.C, p. 10); our own choice: Flat cost of 2 basis points per unit traded.
- Rule 9: found in the paper (Section I.B, p. 9); our own choice: Gross exposure limit of 2 forced by the engine, applied by proportional scaling.

## What a second reading of the paper found
Sent back for correction before the code was written.

- The rules scale all weights down when gross exposure exceeds 2. The paper's main specification has no leverage cap; limiting leverage appears only as an Internet Appendix robustness test, relative to the unconditional portfolio. Remove the cap and use the optimised weights as they are, unless the engine itself forces a limit. (the paper: "our findings are also robust to constraining the leverage of the conditional multifactor portfolio")
- The covered side strategy names time-series momentum, cross-sectional momentum and carry factors on the 14 futures. The rules use only cross-sectional momentum plus a long-ES market factor. Add a time-series momentum factor, which is computable from these prices, with its own a and b, and record carry as omitted if it cannot be computed.

## Notes from extraction to coding
Month-ends: use the last session of each calendar month in the history, including the current decision date. Skip a partial first month when computing sigma if it has fewer than 15 daily returns.

Momentum at month-end t needs month-end values at t-12 and t-1. Break ranking ties by instrument list order. The number per leg is round(0.3 x 14) = 4.

Indexing: with formation dates t = 1..T that have a following month's return, plus the current date T+1, the returns sample has T rows. The cost term averages over the T transitions from t to t+1, for t = 1..T, and the last one ends at the current date's positions.

Numerics: 1/sigma_t is large, so replace it with q_t = s/sigma_t, where s is the median sigma over the estimation sample. This only rescales b and does not change the solution or the non-negativity constraint. Use the same q_t in the returns, the positions and the current weights.

Solver: the problem is concave (a quadratic plus an L1 cost term, with eta >= 0) in 4 variables. Use a deterministic numpy method, for example ADMM with an auxiliary variable for the cost term and a non-negative copy of eta, starting from zero with a fixed iteration limit and tolerance. Projected subgradient with diminishing steps, keeping the best objective value, also works. Clip tiny negative values to zero. Use ddof=1 for the covariance and standard deviations.

The gross limit is an engine constraint only: do not put it into the optimisation. Apply it to the final weights after netting ES=F across the two factors, and only when their absolute sum exceeds 2.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review condmv-futures-demiguel-2024 --match yes` (or `--match no --note "..."`)
