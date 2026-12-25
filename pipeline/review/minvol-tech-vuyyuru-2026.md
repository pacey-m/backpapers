# Market-Hedged Minimum-Volatility Portfolio of Technology Stocks (`minvol-tech-vuyyuru-2026`)

- Outcome: **published** on 2026-12-25 (AI-generated, unverified)
- Paper: An Empirical Evaluation of Portfolio Optimisation in US Technology Equities (Amulya Vuyyuru, 2026). https://doi.org/10.2139/ssrn.7808838
- Found by: ssrn (`doi:10.2139/ssrn.7808838`); text used: abstract only (no open full text)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The abstract describes long-only optimised portfolios of technology stocks, which can be computed from daily closes. Because the paper hand-picks six of today's winners, we select the technology-like names point in time from the S&P 500 and hedge the market.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: 1.14, annual return: None, annual vol: None
- Where: Abstract: out-of-sample Sharpe ratio of the Minimum Volatility portfolio (chronological 70:30 split of 2020-2025 data). It is for the paper's long-only, unhedged, fixed six-stock portfolio, not our hedged point-in-time version.

## Notes from extraction to coding
Solve the minimum-variance problem deterministically with numpy, for example by projected gradient descent onto the simplex, starting from equal weights with step 1/(2*largest eigenvalue of the covariance), up to about 5000 iterations or until the change is below 1e-10. Set weights below 1e-6 to zero and renormalise. Break correlation ties by ticker name. Do not forward-fill missing stock prices when testing candidate eligibility. XLK is a signal only and must always have weight 0. Keep SPY out of the candidate set even though it is a column in the price frame.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review minvol-tech-vuyyuru-2026 --match yes` (or `--match no --note "..."`)
