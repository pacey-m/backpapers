# Volatility Timing across Stock, Bond and Gold Futures (`voltiming-fleming-2003`)

- Outcome: **published** on 2026-12-26 (AI-generated, unverified)
- Paper: The economic value of volatility timing using “realized” volatility (Jeff Fleming, Chris Kirby, Barbara Ostdiek, 2003). https://doi.org/10.1016/s0304-405x(02)00259-3
- Found by: openalex (`doi:10.2139/ssrn.276921`); text used: abstract only (no open full text)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The idea is a daily mean-variance allocation across stock, bond and gold futures driven only by a changing covariance estimate, which can be run on CME daily settlements. The intraday realized-volatility estimator is replaced by an exponentially weighted estimator on daily returns.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use the closed-form solution with np.linalg.solve(Sigma, mu). Sigma is positive definite with 250 or more observations; if the solve fails or mu'z <= 0, return no change. Compute returns per column without forward-filling across missing values, then drop rows with any NaN. Return target weights on every session (no rebalancing band).

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review voltiming-fleming-2003 --match yes` (or `--match no --note "..."`)
