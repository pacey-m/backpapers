# Adaptive-Memory Value Factor Timing (IWD minus IWF) (`adaptive-memory-value-timing-alonso-2026`)

- Outcome: **published** on 2026-12-14 (AI-generated, unverified)
- Paper: When Does a Changepoint Filter Improve Factor Forecasts? (Miquel Noguer Alonso, 2026). https://doi.org/10.5281/zenodo.24958420
- Found by: openalex (`doi:10.5281/zenodo.24958420`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract is about forecasting monthly factor returns with adaptive memory. The tradable core, timing a factor on an adaptively estimated mean, can be tested with ETF factor spreads. The details are filled in by assumption and confidence is low.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Build the monthly series from month-end adjusted closes. With about 700 sessions of history (about 33 months), the 36-month minimum may need to be relaxed to the available months, at least 24. The exponential weights should be normalised to sum to 1.

## Validation
- Code attempts: 2 (passed on the first try: no)
- Attempt 1 failed: data_coverage: lookback 1320 needs 566 more sessions before 2015-01-02; reduce lookback or move config.DATA_START earlier

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review adaptive-memory-value-timing-alonso-2026 --match yes` (or `--match no --note "..."`)
