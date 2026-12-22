# Size Spread During the Halloween Winter Window (`halloween-size-spread-aharon-2019`)

- Outcome: **published** on 2026-12-22 (AI-generated, unverified)
- Paper: The Size Effect Is Alive and Well, and Hiding behind Calendar Anomalies (David Y. Aharon, Mahmoud Qadan, 2019). https://doi.org/10.3905/jpm.2019.1.088
- Found by: openalex (`doi:10.3905/jpm.2019.1.088`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. Only the abstract is available. It says the size effect is concentrated in calendar anomalies, so I implemented a small-minus-large ETF spread held only in the Halloween winter window (November to April), the most standard testable calendar condition that the library does not already cover.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Monthly decisions: the weights set on the last session of month m depend on the calendar month of the next session (m+1). Weights are the same for every month-end in the window; no turnover is needed within it beyond drift.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review halloween-size-spread-aharon-2019 --match yes` (or `--match no --note "..."`)
