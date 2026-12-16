# Silver Crash-Risk Avoidance with a Volatility Percentile Gate (`silver-crash-avoid-vol-qi-2026`)

- Outcome: **published** on 2026-12-16 (AI-generated, unverified)
- Paper: Flash crash early warning in the silver spot market: a GARCH-EVT-ML framework with SHAP interpretability (Yuanyuan Qi, 2026). https://doi.org/10.1080/13504851.2026.2774388
- Found by: openalex (`doi:10.1080/13504851.2026.2774388`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. Only the abstract is available. It describes a rule that avoids silver when the predicted crash probability is above its 85th percentile, and its two dominant predictors are volatility measures. I implement a daily SLV version that uses an EWMA volatility percentile as a stand-in for the unavailable GARCH-EVT-ML probability.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Long-only SLV, weight 1 or 0. Warm-up needs at least 250 return observations before the first signal; before that, hold no position. Use a rolling window of at most 500 sessions for the percentile.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review silver-crash-avoid-vol-qi-2026 --match yes` (or `--match no --note "..."`)
