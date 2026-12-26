# AI-Linkage Minimum Connectedness Portfolio on China's Industrial Chain (`ai-chain-connectedness-yang-2026`)

- Outcome: **published** on 2026-12-26 (AI-generated, unverified)
- Paper: Dynamic Linkages and Asset Allocation Across China’s Industrial Chain in the AI Era (Xuemei Yang, Wang Gao, Yuanyuan Jiang, 2026). https://doi.org/10.3390/math14214046
- Found by: openalex (`doi:10.3390/math14214046`); text used: abstract only (no open full text)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The abstract describes a testable allocation across three industrial-chain stages, built from each stage's time-varying response to AI information and the linkages between those responses. All of this can be approximated with daily ETF prices, although only loosely.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
The universe includes ROBO with weight always 0. Drop dates where any of the four prices is missing before computing returns. For the OLS initialisation on the first 100 observations of x_t: A0 is the OLS VAR(1) without intercept, Sigma0 the residual covariance, and P0 the OLS covariance of the coefficient estimates, kron(Sigma0, (X'X)^-1) with an ordering that matches how a and Z_t are stacked. Start filtering at observation 101. Symmetrise P and Sigma after each update for numerical stability. Clip rho to [-0.999, 0.999]. If any result is not finite, return no change (or cash on the first decision). If all clipped weights are zero, use equal weights.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review ai-chain-connectedness-yang-2026 --match yes` (or `--match no --note "..."`)
