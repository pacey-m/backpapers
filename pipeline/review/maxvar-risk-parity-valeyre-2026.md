# Cross-Asset Risk Parity with the Maximum Variance Correlation Estimator (`maxvar-risk-parity-valeyre-2026`)

- Outcome: **published** on 2026-12-07 (AI-generated, unverified)
- Paper: Cleaning correlation matrices with external information: a review and the Maximum Variance estimator (Sébastien Valeyre, 2026). https://arxiv.org/abs/2611.30843
- Found by: arxiv (`arxiv:2611.30843`); text used: arXiv HTML (https://arxiv.org/html/2611.30843)
- Model: claude-opus-5-5
- Decision: replicate. The paper's test is a risk-parity portfolio of stock-index, bond and currency futures whose weights come only from daily volatilities and a cleaned correlation matrix. Both can be computed from daily prices of liquid equity, bond and currency ETFs that proxy the futures.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: 1.28, annual return: None, annual vol: None
- Where: Table 3: Sharpe ratio over 1993-2018, before costs, of the risk parity portfolio with the MaxVar estimator (K=3), eta'=1/750, on 47 futures. The same table gives 1.24 with the RIE and 1.17 with the empirical matrix.

## Notes from extraction to coding
Use numpy.linalg.eigh for every symmetric eigen-decomposition; take the eigenvector with the largest eigenvalue for each group block. Fix signs so results are deterministic: make each p_g have a positive component sum, and multiply each column of Omega by the sign of its largest-magnitude entry. If any ETF has missing prices in the window, drop it from that decision's calculation, give it weight 0, and recompute n and delta. Use simple returns. The 10% volatility target uses daily covariance = diag(v) Fhat diag(v), annualised by multiplying by 252 before the square root. On the first decision with fewer than about 260 sessions of history, return zero weights. All ETFs in the list have traded since 2012 or earlier, so the full backtest is available.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review maxvar-risk-parity-valeyre-2026 --match yes` (or `--match no --note "..."`)
