# Distribution Timing Across Five Stock Markets (`distribution-timing-jondeau-2012`)

- Outcome: **published** on 2026-12-26 (AI-generated, unverified)
- Paper: On the Importance of Time Variability in Higher Moments for Asset Allocation (Éric Jondeau, Michael Rockinger, 2012). https://doi.org/10.1093/jjfinec/nbr006
- Found by: openalex (`doi:10.1093/jjfinec/nbr006`); text used: abstract only (no open full text)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The abstract describes a weekly allocation across five large stock markets from forecasts of mean, variance, skewness and kurtosis, all of which can be estimated from daily ETF prices. Only the abstract is available, so the forecasting model is a simplified version with stated assumptions.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Weekly closes: group the daily history by calendar week and take the last close of each; the decision date closes the current week. Work in decimal weekly returns (not percent). GARCH likelihood: -0.5*sum(log h_t + e_t^2/h_t); on ties keep the first pair in grid order (a ascending, then b). If v is zero or any input is NaN, hold no position.

Optimiser: the objective is concave in w (the quartic Taylor utility has a strictly negative second derivative), so use deterministic projected gradient ascent from w = 0 with backtracking line search, up to about 500 iterations, stopping when the improvement is negligible (for example < 1e-12). The gradient follows analytically from the scenario matrix. Project exactly onto the intersection of the box [-1, 1] and the L1 ball of radius 2: soft-threshold then clip, x_i = sign(y_i)*min(max(|y_i|-t, 0), 1), with t >= 0 found by bisection so that sum|x| <= 2.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review distribution-timing-jondeau-2012 --match yes` (or `--match no --note "..."`)
