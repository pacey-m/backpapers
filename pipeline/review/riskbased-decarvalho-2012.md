# Beta-Hedged Minimum Variance Stock Portfolio (`riskbased-decarvalho-2012`)

- Outcome: **published** on 2026-12-26 (AI-generated, unverified)
- Paper: Demystifying Equity Risk–Based Strategies: A Simple Alpha plus Beta Description (Raul Leote de Carvalho, Xiao Long Lu, Pierre Moulin, 2012). https://doi.org/10.3905/jpm.2012.38.3.056
- Found by: openalex (`doi:10.3905/jpm.2012.38.3.056`); text used: abstract only (no open full text)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper's risk-based portfolios, including minimum variance, can be built from daily prices of S&P 500 members. Because the paper explains them as market exposure plus factor tilts, we test the minimum variance portfolio with its market beta hedged out.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
The universe columns include SPY alongside the members: exclude SPY from the stock set. Solve the quadratic programme with numpy only, for example accelerated projected gradient (FISTA) starting from equal weights, step 1/L with L = 2 x the largest eigenvalue of the covariance estimate, projecting onto {0 <= w <= 0.05, sum w = 1} by bisection on the shift; stop when the largest weight change is below 1e-7 or after 5000 iterations. Give any stock with zero sample variance zero weight (drop it before estimation). If fewer than 100 stocks are eligible or SPY lacks the 253 closes, return all zeros. Do not forward-fill missing prices to make a stock eligible.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review riskbased-decarvalho-2012 --match yes` (or `--match no --note "..."`)
