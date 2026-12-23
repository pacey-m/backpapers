# Quantile Combination Forecast Timing of SPY (`quantile-combination-spy-lima-2016`)

- Outcome: **published** on 2026-12-23 (AI-generated, unverified)
- Paper: Out-of-Sample Return Predictability: A Quantile Combination Approach (Luiz Renato Lima, Fanning Meng, 2016). https://doi.org/10.1002/jae.2549
- Found by: openalex (`doi:10.1002/jae.2549`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. Only the abstract is available. It describes LASSO-selected predictors feeding quantile regressions whose forecasts are averaged to predict the equity premium. I built a price-only version of that on SPY, going long or short by the sign of the forecast.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Resample daily closes to weekly (last session of the week). Drop windows with NaNs. Use at most the last 130 weeks. If the window has fewer than 60 weekly observations, hold the previous position, or go long if there is none. For IRLS quantile regression use weights w=max(|r|,1e-4)^-1 times (tau if r>=0 else 1-tau), solved by weighted least squares with a ridge of 1e-8.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review quantile-combination-spy-lima-2016 --match yes` (or `--match no --note "..."`)
