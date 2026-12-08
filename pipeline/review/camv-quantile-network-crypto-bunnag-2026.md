# Connectedness-Adjusted Minimum-Variance Crypto Portfolio (Lower-Tail Quantile Network) (`camv-quantile-network-crypto-bunnag-2026`)

- Outcome: **published** on 2026-12-08 (AI-generated, unverified)
- Paper: Joint Adaptive Quantile Network VAR and Connectedness-Adjusted Portfolio Allocation: Evidence from Cryptocurrency Markets (Tanattrin Bunnag, 2026). https://doi.org/10.20944/preprints202611.1482.v1
- Found by: openalex (`doi:10.20944/preprints202611.1482.v1`); text used: abstract only (no open full text)
- Model: claude-opus-5-5
- Decision: replicate. The portfolio signal, a quantile VAR connectedness network turned into transmitter scores that tilt a minimum-variance crypto portfolio, can be computed from daily closes of five coins with numpy only. The paper's spline-penalised joint estimator is replaced by a plain equation-by-equation 5% quantile VAR(1). Only the abstract is available, so the remaining details are our assumptions.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use log returns for the quantile VAR and simple returns for the min-variance covariance. The regressor matrix is [1, r_{t-1}] for t = 2..690 of the window. Compute psi = A^h with numpy.linalg.matrix_power. For the GFEVD numerator use (Psi_h @ Sigma)[i, j] ** 2 / Sigma[j, j]; the denominator is (Psi_h @ Sigma @ Psi_h.T)[i, i]. If the IRLS solve fails (singular matrix), fall back to the OLS coefficients for that equation. If all adjusted weights are zero, use equal weights. Keep the code deterministic.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review camv-quantile-network-crypto-bunnag-2026 --match yes` (or `--match no --note "..."`)
