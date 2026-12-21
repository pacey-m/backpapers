# Smart Beta Factor Timing with Combined Cycle and Relative-Strength Signals (`factor-timing-combined-hodges-2017`)

- Outcome: **published** on 2026-12-21 (AI-generated, unverified)
- Paper: Factor Timing with Cross-Sectional and Time-Series Predictors (Philip Hodges, Ked Hogan, Justin R. Peterson, Andrew Ang, 2017). https://doi.org/10.3905/jpm.2017.44.1.030
- Found by: openalex (`doi:10.3905/jpm.2017.44.1.030`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. Only the abstract is available. It describes timing smart-beta factors by combining several predictors (business cycle, relative strength, and others), which can be approximated with factor ETFs hedged against SPY and price-only signals.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
VLUE, MTUM, QUAL and USMV start in 2011-2013, so warm-up is fine. Use the last session of each month for the month-end close. The relative-strength vote needs 13 month-end closes; the 10-month SMA includes the current month-end. If a factor's data is missing, set its score to 0. SPY weight is the negative sum of the factor ETF weights.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review factor-timing-combined-hodges-2017 --match yes` (or `--match no --note "..."`)
