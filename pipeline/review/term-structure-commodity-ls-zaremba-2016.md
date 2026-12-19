# Commodity Term-Structure (Roll Yield) Long-Short (`term-structure-commodity-ls-zaremba-2016`)

- Outcome: **published** on 2026-12-19 (AI-generated, unverified)
- Paper: Strategies Based on Momentum and Term Structure in Financialized Commodity Markets (Adam Zaremba, 2016). https://doi.org/10.20409/berj.2016116803
- Found by: openalex (`doi:10.20409/berj.2016116803`); text used: open-access PDF (https://www.berjournal.com/?file_id=316), read in memory
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The paper's headline term-structure strategy (long-short by roll yield across commodity futures) can be built from CME futures with the engine's roll-yield feed. The financialization sort needs CFTC positioning data that the engine does not have, so we test the all-markets version.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: 0.8, annual return: None, annual vol: None
- Where: Table 2, 1-2 term spread, 'All' column (1987-2013), Sharpe ratio 0.80; the paper lists it beside monthly mean 0.92% and monthly st.dev 4.00%.

## Notes from extraction to coding
Use the engine's roll-yield accessor for each future on the decision date. Skip names with NaN. Hold zero in a name with no valid value. If fewer than 6 names are valid, hold nothing. Futures weights are notional exposure.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review term-structure-commodity-ls-zaremba-2016 --match yes` (or `--match no --note "..."`)
