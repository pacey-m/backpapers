# Bitcoin Monday Seasonality (`bitcoin-monday-effect-fraz-2019`)

- Outcome: **published** on 2026-12-19 (AI-generated, unverified)
- Paper: Seasonality in Bitcoin Market (Ahmad Fraz, Arshad Hassan, Sumayya Chughtai, 2019). https://doi.org/10.51239/nrjss.v0i0.78
- Found by: openalex (`doi:10.51239/nrjss.v0i0.78`); text used: abstract only (open-access PDF unreadable or too short)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. Only the abstract is available, but it describes a Monday day-of-week effect in Bitcoin that can be tested directly on BTC-USD daily closes. I implemented it as a long-only rule and used the November month effect as a separate entry.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
The weekday of a session is the weekday of its UTC date. Saturday decision sets weight 1.0, Sunday decision sets weight 0, and all other days 0. The position is held from the Sunday close to the Monday close.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review bitcoin-monday-effect-fraz-2019 --match yes` (or `--match no --note "..."`)
