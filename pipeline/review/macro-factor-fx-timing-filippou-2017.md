# Macro-Factor Forecast Timing of Currency Carry, Dollar Carry and Momentum (`macro-factor-fx-timing-filippou-2017`)

- Outcome: **not_replicable** on 2026-12-18 (AI-generated, unverified)
- Paper: Common Macro Factors and Currency Premia (Ilias Filippou, Mark Taylor, 2017). https://doi.org/10.1017/s0022109017000424
- Found by: openalex (`doi:10.1017/s0022109017000424`); text used: open-access PDF (https://wrap.warwick.ac.uk/id/eprint/77572/1/WRAP_Filippou%20and%20Taylor%20%28JFQA%202015%29.pdf), read in memory
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: not_replicable. The paper's own trading rule enters carry, dollar-carry and momentum portfolios only when a forecast from principal-component factors of 127 US and 97 global macro series is positive. Those macro panels and the forward-rate data are not available as free daily price series. The unconditional strategies are already in the library.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: Table 6 Panel A reports out-of-sample Sharpe ratios of the conditional carry strategy (1.55 with multiple predictors, All countries). Not used here because the strategy is not replicable.

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review macro-factor-fx-timing-filippou-2017 --match yes` (or `--match no --note "..."`)
