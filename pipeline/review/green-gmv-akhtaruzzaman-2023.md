# Minimum-Variance Portfolio with a Green Bond (GARCH-EVT-Copula) (`green-gmv-akhtaruzzaman-2023`)

- Outcome: **published** on 2026-12-26 (AI-generated, unverified)
- Paper: Does green improve portfolio optimisation? (Md Akhtaruzzaman, Ameet Kumar Banerjee, Sabri Boubaker, Faten Moussa, 2023). https://doi.org/10.1016/j.eneco.2023.106831
- Found by: openalex (`doi:10.1016/j.eneco.2023.106831`); text used: abstract only (no open full text)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper builds portfolios from return-based forecasts over several asset classes including a green asset, and this can be tested with daily ETF prices. Only the abstract is available, so the asset list and model settings are our own assumptions.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
- Only numpy, pandas and math. For the inverse normal CDF use an Acklam-style rational approximation or bisection on math.erf.
- No random numbers are needed.
- Solve the long-only GMV exactly by enumerating all 31 non-empty subsets of the 5 assets. For each, w = inv(Cov_sub)*1 / (1' inv(Cov_sub)*1). Keep the solutions with all weights >= 0 and pick the lowest variance.
- The GARCH grid can be vectorised over all (a, b) pairs with one loop over time.
- If a tail has fewer than 5 exceedances or a0 - 2*a1 <= 0, use an exponential tail (xi = 0, beta = mean(y)).
- If xi < 0 and 1 + xi*y/beta <= 0, set the tail probability to the clip bound.
- The tail quantile inverts q = p*(1 + xi*y/beta)^(-1/xi): y = beta/xi*((q/p)^(-xi) - 1), and z = lower threshold - y or upper threshold + y.
- The engine supplies up to about 700 sessions; use only the last 251 joint closes. Do not forward-fill across GRNB's pre-listing period.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review green-gmv-akhtaruzzaman-2023 --match yes` (or `--match no --note "..."`)
