# HAR Volatility Targeting on Turkish Equities (`har-voltarget-bakir-2026`)

- Outcome: **published** on 2026-12-26 (AI-generated, unverified)
- Paper: The Predictive Redundancy of Volatility Connectedness: A Forecasting Audit of Borsa İstanbul Sector Indices (Muhammed Raşid BAKIR, 2026). https://doi.org/10.1016/j.iref.2026.106306
- Found by: openalex (`doi:10.1016/j.iref.2026.106306`); text used: abstract only (no open full text)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The abstract mentions a volatility-targeting overlay built on realized-variance forecasts, which can be tested with daily prices of a Turkish equity ETF. It is a loose proxy, using the no-network autoregressive forecast that the paper finds is not improved by connectedness.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Build v, D, W and M from the price history passed in, dropping NaNs. The regression sample is the last 500 rows where D, W, M and the 5-session forward mean are all defined, using no data after the decision date. Use numpy.linalg.lstsq with an intercept. If V is zero or not finite, return zero weight. The floor also handles negative forecasts.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review har-voltarget-bakir-2026 --match yes` (or `--match no --note "..."`)
