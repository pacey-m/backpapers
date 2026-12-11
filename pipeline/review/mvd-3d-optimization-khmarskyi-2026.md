# 3D Mean-Variance-Disagreement Optimization on S&P 500 Stocks (`mvd-3d-optimization-khmarskyi-2026`)

- Outcome: **published** on 2026-12-11 (AI-generated, unverified)
- Paper: 3D Portfolio Optimization: Jointly Optimizing Return, Risk, and Disagreement (Valentyn Khmarskyi, 2026). https://doi.org/10.2139/ssrn.7687901
- Found by: ssrn (`doi:10.2139/ssrn.7687901#3d-mean-variance-disagreement-optimization`); text used: abstract only (no open full text)
- One of several strategies in this paper: 3D mean-variance-disagreement optimization: Each month, form a long-only portfolio of stocks by maximizing the expected return (a composite anomaly score) minus a variance penalty minus a penalty on a disagreement covariance matrix built from anomaly-signal dispersion. The paper compares this portfolio with classical mean-variance and with equal weights.
- Model: claude-opus-5-5
- Decision: replicate. The composite anomaly score and the anomaly-disagreement matrix can be approximated with price-based anomalies (momentum, 52-week high, short-term reversal, idiosyncratic volatility, MAX, beta) on point-in-time S&P 500 members, and the optimiser needs only a return covariance matrix. The paper's broad anomaly set includes accounting characteristics we cannot reproduce, so this is a loose, low-confidence proxy. It differs from the main entry (a sort on disagreement) because it penalises disagreement inside an optimised long-only portfolio driven by the composite score.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use daily simple returns from adjusted closes. Eligibility needs 253 consecutive non-missing closes ending at the decision date, so the first valid decision is about one year after the S&P 500 price data begins. Before that, return no position or zero weights. For the regressions, use closed-form OLS with numpy (beta = cov(r_i, m)/var(m); residuals = r_i - a - b*m; use ddof=1 for the residual std). Capped-simplex projection: find tau by bisection (100 iterations) such that sum(clip(v - tau, 0, 0.05)) = 1, then set w = clip(v - tau, 0, 0.05). If fewer than 20 stocks are eligible the cap cannot be met, so raise it to 1/N. Compute the largest eigenvalue with numpy.linalg.eigvalsh on the symmetric matrix Sigma_n + D_n. If mean(diag(D)) is 0, which is degenerate, skip the D term. Weights below 1e-6 can be set to 0 and the rest renormalised to sum to 1. The method is fully deterministic, so do not use random initialisation.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review mvd-3d-optimization-khmarskyi-2026 --match yes` (or `--match no --note "..."`)
