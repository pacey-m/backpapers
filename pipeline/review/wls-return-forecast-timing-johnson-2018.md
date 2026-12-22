# Volatility-Weighted Regression Forecast Timing of SPY (`wls-return-forecast-timing-johnson-2018`)

- Outcome: **published** on 2026-12-22 (AI-generated, unverified)
- Paper: A Fresh Look at Return Predictability Using a More Efficient Estimator (Travis L. Johnson, 2018). https://doi.org/10.1093/rapstu/ray010
- Found by: openalex (`doi:10.1093/rapstu/ray010`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. Only the abstract is available. It describes a volatility-weighted least squares predictive regression for returns, so I built a price-only version that times SPY with a WLS forecast. Dividend yield and the other fundamental predictors are not available as free price series, so a price-based valuation proxy replaces them.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use np.linalg with weights sqrt(w) scaling of rows. Skip trading (hold the previous weight, or 0 if none) if fewer than 150 usable regression observations. Align strictly: x_t and sigma2_t use data through t, the target is r_{t+1}. The last observation, whose target is unknown, is used only for the forecast.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review wls-return-forecast-timing-johnson-2018 --match yes` (or `--match no --note "..."`)
