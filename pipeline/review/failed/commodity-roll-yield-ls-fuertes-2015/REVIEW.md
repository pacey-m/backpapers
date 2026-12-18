# Commodity Term-Structure (Roll-Yield) Long-Short Quintiles (`commodity-roll-yield-ls-fuertes-2015`)

- Outcome: **failed** on 2026-12-18 (AI-generated, unverified)
- Paper: Commodity Strategies Based on Momentum, Term Structure, and Idiosyncratic Volatility (Ana-María Fuertes, Joëlle Miffre, Adrián Fernández-Pérez, 2015). https://doi.org/10.1002/fut.21656
- Found by: openalex (`doi:10.1002/fut.21656#commodity-term-structure-roll-yield`); text used: open-access PDF (https://openaccess.city.ac.uk/id/eprint/6418/1/JFM_SSRN_13Jan2014.pdf), read in memory
- One of several strategies in this paper: Commodity term structure (roll yield): Each month, rank commodities by the log price difference between front and second-nearest futures averaged over the past R months. Buy the highest-roll-yield quintile and short the lowest, and hold for one month. This needs futures curve data.
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The term-structure (roll-yield) long-short quintile strategy can be built from the engine's futures roll-yield readings on CME commodity futures. Its signal differs from the triple-screen entry and from the other library entries.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
If the roll-yield history is not accessible beyond the decision date, use the decision-date roll yield only. Skip commodities with NaN signals. Weights sum to zero (+0.5 / -0.5).

## Validation
- Code attempts: 1 (passed on the first try: no)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review commodity-roll-yield-ls-fuertes-2015 --match yes` (or `--match no --note "..."`)
