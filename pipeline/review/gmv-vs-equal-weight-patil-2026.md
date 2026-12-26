# Minimum-Variance Stocks Hedged with the Equal-Weight Index (`gmv-vs-equal-weight-patil-2026`)

- Outcome: **published** on 2026-12-26 (AI-generated, unverified)
- Paper: Relative Out-of-Sample Performance and Robustness of Equal-Weight, Global Minimum-Variance and Hierarchical Risk-Parity Portfolios: Evidence from Point-in-Time NIFTY 100 Constituents (Atharva Patil, Mohd Faisal Ansari, 2026). https://doi.org/10.2139/ssrn.7686223
- Found by: ssrn (`doi:10.2139/ssrn.7686223`); text used: abstract only (no open full text)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The portfolio construction needs only past prices, so global minimum-variance against equal weight can be tested monthly on point-in-time S&P 500 members in place of NIFTY 100. Only the abstract is available, so the estimation details are our own assumptions.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Drop any stock with a missing price in the 501-session window; do not forward-fill. RSP is only the short leg and must not be treated as an eligible stock.

Ledoit-Wolf shortcut: with X the T x N demeaned return matrix, sum_t ||x_t x_t' - S||_F^2 = sum_t (x_t'x_t)^2 - T*||S||_F^2.

Solve the long-only minimum-variance problem deterministically in numpy, for example with accelerated projected gradient (FISTA) on the simplex. Start from equal weights, use step 1/(2*largest eigenvalue of Sigma), and stop when the largest weight change is below 1e-8 or after 10,000 iterations.

Keep the sum of absolute weights at or below 2 despite floating-point rounding, for example by scaling both legs by 0.9999.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review gmv-vs-equal-weight-patil-2026 --match yes` (or `--match no --note "..."`)
