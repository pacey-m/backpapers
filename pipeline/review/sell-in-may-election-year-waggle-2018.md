# Sell in May in Election Years Only (`sell-in-may-election-year-waggle-2018`)

- Outcome: **published** on 2026-12-22 (AI-generated, unverified)
- Paper: Is the “sell in May and go away” adage the result of an election-year effect? (Doug Waggle, Pankaj Agrrawal, 2018). https://doi.org/10.1108/mf-12-2017-0505
- Found by: openalex (`doi:10.1108/mf-12-2017-0505`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract describes a seasonal rule (sell in May, buy in November) that works only around US election years, which can be implemented with SPY and a calendar of months and years. Implemented from the abstract only.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Monthly rebalance: on the last session of each month, use the next calendar month and its year to pick the weight (e.g. the April 2020 month-end decides the May 2020 position: -1). December month-end uses January of the next year (long).

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review sell-in-may-election-year-waggle-2018 --match yes` (or `--match no --note "..."`)
