# Multi-Factor Expected Return Model (Price-Based Factors) (`expected-return-factors-haugen-1996`)

- Outcome: **published** on 2026-12-25 (AI-generated, unverified)
- Paper: Commonality in the determinants of expected stock returns (Robert A. Haugen, Nardin L. Baker, 1996). https://doi.org/10.1016/0304-405x(95)00868-f
- Found by: openalex (`doi:10.1016/0304-405x(95)00868-f`); text used: abstract only (no open full text)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper's core method, forecasting stock returns from many characteristics using trailing average cross-sectional regression slopes, can be run with its price-history and risk characteristics on S&P 500 members. The accounting and volume characteristics are not available, so this is a loose proxy.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Build month-end prices by taking the last row of each calendar month in the window; do not forward-fill over long gaps. Compute daily returns without filling missing prices. Regression s uses characteristics at month-end s and the return to s+1, for the 12 values of s immediately before the decision month-end; skip any s lacking 12 earlier month-ends or 126 earlier daily returns. A stock needs a valid price at s+1 to enter that regression. Use numpy.linalg.lstsq, since the characteristics are correlated. If a characteristic has zero standard deviation, set it to 0. Break forecast ties by ticker name so results are deterministic.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review expected-return-factors-haugen-1996 --match yes` (or `--match no --note "..."`)
