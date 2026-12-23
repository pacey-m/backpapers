# Momentum-of-Predictability Volatility Forecast Timing of SPY (`mop-vol-switch-timing-zhang-2019`)

- Outcome: **published** on 2026-12-23 (AI-generated, unverified)
- Paper: Out‐of‐sample volatility prediction: A new mixed‐frequency approach (Yaojie Zhang, Feng Ma, Tianyi Wang, Li Liu, 2019). https://doi.org/10.1002/for.2590
- Found by: openalex (`doi:10.1002/for.2590`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract describes a model-switching volatility forecast (GARCH-class versus HAR-RV-type, chosen by recent forecasting performance). Daily closes can approximate it, and I turn the forecast into a SPY exposure rule that is out of the market about half the time.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Forecasts of Model G for all past dates come from one pass of the recursion. The HAR coefficients are fitted once per decision date and applied to past regressors for the evaluation. Skip the decision if the data is insufficient or the OLS is singular (hold the previous position, or 0 at the start). Targets that would use data beyond the decision date must be excluded.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review mop-vol-switch-timing-zhang-2019 --match yes` (or `--match no --note "..."`)
