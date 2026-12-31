# Conditional Multifactor Volatility-Managed Portfolio (ETF factor proxies) (`multifactor-volmanaged-demiguel-2024`)

- Outcome: **published** on 2026-12-31 (AI-generated, unverified)
- Paper: A Multifactor Perspective on Volatility‐Managed Portfolios (Victor DeMiguel, Alberto Martín-Utrera, Raman Uppal, 2024). https://doi.org/10.1111/jofi.13395
- Found by: openalex (`doi:10.1111/jofi.13395`); text used: full text (https://lbsresearch.london.edu/id/eprint/3716/1/The%20Journal%20of%20Finance%20-%202024%20-%20DeMIGUEL%20-%20A%20Multifactor%20Perspective%20on%20Volatility%E2%80%90Managed%20Portfolios.pdf), read in memory, references and proofs removed (7,689 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The authors' rule (factor weights linear in inverse market volatility, fitted by cost-aware mean-variance optimisation) needs factor returns and market volatility, which liquid ETF spreads can stand in for; only the cost estimate inside the optimiser has to be simplified. The abstract-only entry was wrong: the weights do not come from inverting the current factor covariance matrix.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: 1.062, annual return: 0.477, annual vol: 0.449
- Where: Table II, column CMV, p. 18: conditional mean-variance multifactor portfolio with nine stock-level factors, out of sample January 1977 to December 2020, net of transaction costs with trading diversification.

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section I.A, Data, p. 6); our own choice: The ETF proxy for each factor, and leaving out CMA and IA.
- Rule 2: found in the paper (Appendix, Factor Definitions, item (ix)); our own choice: SPLV and SPHB as the legs, scaling by inverse beta, the 252-session beta window with a 126 minimum, and the 0.6 shrinkage.
- Rule 3: found in the paper (Section I.B, equation (3), p. 8); our own choice: SPY as the market.
- Rule 4: found in the paper (Section I.B, p. 8)
- Rule 5: found in the paper (Section II.B, p. 17); our own choice: The 700-session cap and the 18-pair minimum.
- Rule 6: found in the paper (Section I.B, equation (6), p. 8; gamma = 5 in Section II.A)
- Rule 7: found in the paper (Section I.B, p. 9)
- Rule 8: found in the paper (Section I.C, equations (10) and (12), pp. 10); our own choice: A constant kappa of 3 bps for every ETF and month in place of half the Abdi-Ranaldo spread.
- Rule 9: found in the paper (Section I.B, p. 9)
- Rule 10: our own choice: The whole rule: common rescaling so that gross exposure is at most 2.
- Rule 11: found in the paper (Footnote 10, p. 9)

## What a second reading of the paper found
Sent back for correction before the code was written.

- Rules set kappa at a flat 3 bps ("our choice"). The paper (Section I.C, eq. 12) computes it monthly per security: half the Abdi-Ranaldo two-day spread, sqrt(max{4(c_d-mid_d)(c_d-mid_{d+1}),0}) averaged over the month's days, using log close and high-low midpoint. Apply this to each ETF, if daily highs and lows are available. (the paper: "we use the two-day corrected method proposed by Abdi and Ranaldo (2017)")

## Notes from extraction to coding
Month-ends are the last session of each calendar month in the history; the call date is the current month-end. A month is usable as state t only if it has at least 15 daily SPY returns in the window, the previous month-end is in the window (drop the partial first month) and both betas have at least 126 daily returns. The estimation pairs are (t, t+1) with t+1 no later than the current month. Use ddof=1 for sigma_t and Sigma. For numerical conditioning, replace 1/sigma_t with s/sigma_t, where s is the mean sigma_t over the window's states, including the current one. This only rescales b and leaves the weights unchanged. Solve the convex problem deterministically with numpy, for example by ADMM with splits z = A*eta (soft-thresholding for the L1 cost, A stacking kappa/(number of trade periods) times the monthly trade vectors) and v = eta >= 0 (projection). Use a fixed iteration cap and tolerance, add a 1e-10 ridge to the linear system, and return the non-negative copy v. Kappa = 0.0003 enters only the optimiser's penalty; do not try to estimate spreads from closes. Return weights for the eight traded ETFs only, with BIL at 0 or omitted. Net all factor legs into one weight per ETF.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review multifactor-volmanaged-demiguel-2024 --match yes` (or `--match no --note "..."`)
