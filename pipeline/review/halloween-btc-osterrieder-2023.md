# Halloween Effect on Bitcoin (Long November-April) (`halloween-btc-osterrieder-2023`)

- Outcome: **published** on 2026-12-23 (AI-generated, unverified)
- Paper: Unraveling market mysteries: a comprehensive review of financial anomalies and puzzles (Joerg Robert Osterrieder, Michael Seigne, 2023). https://doi.org/10.12688/openreseurope.16436.1
- Found by: openalex (`doi:10.12688/openreseurope.16436.1`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract of this review lists the Halloween effect among its seasonal anomalies. It can be tested with daily prices. None of the existing ids covers it on Bitcoin, so I implemented a long-Bitcoin Halloween rule that is out of the market half the time.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Rebalance monthly on the last session of each month. Return weight 1.0 if the decision date's month is in {10,11,12,1,2,3}, else 0.0. Trades fill at the next session's close.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review halloween-btc-osterrieder-2023 --match yes` (or `--match no --note "..."`)
