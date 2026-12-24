# Mark Twain Effect: Short SPY in October (`mark-twain-october-short-agrrawal-2015`)

- Outcome: **published** on 2026-12-24 (AI-generated, unverified)
- Paper: Seasonality in Stock and Bond ETFs (2001—2014): The Months Are Getting Mixed Up but Santa Delivers on Time (Pankaj Agrrawal, Matthew Skaves, 2015). https://doi.org/10.3905/joi.2015.24.3.129
- Found by: openalex (`doi:10.3905/joi.2015.24.3.129`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract describes four calendar effects on liquid ETFs, all testable from daily closes. I implemented the Mark Twain effect (weak October) as a short-SPY-in-October rule, since the library already has several Halloween, January and Santa rules.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Month-end decisions: on the last session of September return SPY -1.0; on the last session of October return 0; otherwise 0. No look-ahead beyond the decision date.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review mark-twain-october-short-agrrawal-2015 --match yes` (or `--match no --note "..."`)
