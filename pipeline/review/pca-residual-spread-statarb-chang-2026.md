# PCA Residual Spread Contrarian Statistical Arbitrage (S&P 500) (`pca-residual-spread-statarb-chang-2026`)

- Outcome: **published** on 2026-12-21 (AI-generated, unverified)
- Paper: Amortized Neural Filtering for Calibrated Posteriors in Statistical Arbitrage (Minkey Chang, 2026). https://arxiv.org/abs/2610.25802
- Found by: arxiv (`arxiv:2610.25802`); text used: arXiv HTML (https://arxiv.org/html/2610.25802)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The neural filter itself cannot be reproduced, but the paper's baseline (PCA-residual spread, standardized deviation, contrarian dollar-neutral sizing held 20 days) uses only daily prices and can be run on S&P 500 members.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: 0.57, annual return: 0.038, annual vol: 0.067
- Where: Table 1, PCA row (base rule on PCA residuals, KRX 120 stocks, 2018-04 to 2026-07, net of costs).

## Notes from extraction to coding
Need at least 253 closes per stock; drop columns with any NaN in the window. Weights are zero for removed stocks. If fewer than 50 stocks qualify, hold the previous weights or stay flat. Use np.linalg.eigh on the correlation matrix and take the 3 largest eigenvalues. Regress each stock on the factors by least squares with an intercept. Use the last 60 residual days for the cumulative sum.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review pca-residual-spread-statarb-chang-2026 --match yes` (or `--match no --note "..."`)
