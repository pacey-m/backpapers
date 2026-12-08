# Variance-Kurtosis Minimising Portfolio with Higher-Order Average Oracle Filtering (`hoao-variance-kurtosis-ruelloux-2026`)

- Outcome: **published** on 2026-12-08 (AI-generated, unverified)
- Paper: Nonlinear Shrinkage for Higher Moments Estimation in Large Portfolios (Paul Ruelloux, Christian Bongiorno, Damien Challet, 2026). https://arxiv.org/abs/2611.27274
- Found by: arxiv (`arxiv:2611.27274`); text used: arXiv HTML (https://arxiv.org/html/2611.27274)
- Model: claude-opus-5-5
- Decision: replicate. The paper is mainly about estimating risk, but it does build a tradable portfolio: a fully invested long-short portfolio of large US stocks that minimises filtered variance plus a fourth-moment penalty. Both filters (HOAO and CV) need only daily returns, so the idea can be tested on S&P 500 members if the historical calibration is shortened to fit the engine's price window.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: The paper reports only out-of-sample volatility and kurtosis (e.g. Table S1: HOAO at gamma=1, 100-day IS window, annualised OOS volatility 14.11%, kurtosis 4.37), not returns or Sharpe ratios.

## Notes from extraction to coding
Compute G = Z' ((Z Z')**3) Z / T**2 rather than the n^4 tensor. Use numpy.linalg.eigh and reverse the order to get descending eigenvalues. Sign ambiguity of eigenvectors does not matter: B uses squared coordinates and C0 is invariant. Re-centre the rotated test coordinates before taking the variance for the correlation oracle; for B, standardise the test returns with their own mean and sd before rotating. If fewer than 50 eligible members or fewer than 50 valid calibration pairs (early history), return the equal-weight 50-stock portfolio. If at least one pair exists but fewer than 200 are possible, use as many as are available. Use returns from adjusted closes; ignore columns with NaNs inside a window. Gradient of m4 in v: 12 v∘(B(v∘v)) - 8 diag(B)∘v^3. Chain rule to w: D U grad_v. The Hessian can be built analytically or by finite differences (n = 50 is small). The objective is convex, so Newton steps with projection onto sum(w) = 1 converge quickly. The first decision needs about 300 sessions of history for calibration windows.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review hoao-variance-kurtosis-ruelloux-2026 --match yes` (or `--match no --note "..."`)
