# VIX Forecast (HAR) Timing of the S&P 500 (`vix-forecast-har-timing-dudek-2026`)

- Outcome: **published** on 2026-12-18 (AI-generated, unverified)
- Paper: Forecasting the VIX index: a comprehensive benchmark of statistical and machine learning paradigms with feature attribution diagnostics (Grzegorz Dudek, Radosław Pietrzyk, Paweł Pełka, Mateusz Kasprzyk, Piotr Fiszeder, 2026). https://doi.org/10.1016/j.ins.2026.124540
- Found by: openalex (`doi:10.1016/j.ins.2026.124540`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract describes a dynamic trading strategy driven by next-day VIX forecasts. A HAR-style VIX forecast driving an SPY/cash switch can be built from free daily data, though the exact trading rule is not in the abstract.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: 0.763, annual return: 0.1175, annual vol: None
- Where: Abstract only: best model (random forest) trading strategy, Sharpe 0.763 and CAGR 11.75% vs 0.534 for buy-and-hold; the rule differs from ours.

## Notes from extraction to coding
Use numpy lstsq on the trailing window. Align VIX and SPY dates. Features at s must use only data up to s. Target weight on ^VIX must be 0.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review vix-forecast-har-timing-dudek-2026 --match yes` (or `--match no --note "..."`)
