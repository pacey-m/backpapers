# Machine Forecast Disagreement versus Forecast Mean (`mfd-mean-overlap-sun-2026`)

- Outcome: **not_replicable** on 2026-12-17 (AI-generated, unverified)
- Paper: Machine Forecast Disagreement and Return Predictability: The Role of Forecast Means (Licheng Sun, 2026). https://doi.org/10.2139/ssrn.7689518
- Found by: ssrn (`doi:10.2139/ssrn.7689518`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: not_replicable. The signal is the dispersion and mean of return forecasts from several machine-learning models trained on many firm characteristics over long histories. The engine has only adjusted daily prices, a window of about 700 sessions, and no external training, so this cannot be reproduced even approximately.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review mfd-mean-overlap-sun-2026 --match yes` (or `--match no --note "..."`)
