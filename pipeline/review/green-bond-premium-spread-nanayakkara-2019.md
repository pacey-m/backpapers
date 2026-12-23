# Green Bond ETF Minus Conventional Bond ETF Spread (`green-bond-premium-spread-nanayakkara-2019`)

- Outcome: **published** on 2026-12-23 (AI-generated, unverified)
- Paper: Do investors in Green Bond market pay a premium? Global evidence (Madurika Nanayakkara, Sisira R. N. Colombage, 2019). https://doi.org/10.1080/00036846.2019.1591611
- Found by: openalex (`doi:10.1080/00036846.2019.1591611`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The paper is an empirical pricing study, not a trading rule, but its finding that green bonds trade at a premium over comparable conventional bonds can be tested as a long green bond ETF versus short aggregate bond ETF spread. This is a loose proxy, so confidence is low.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
GRNB has traded since 2017-03, so it has about 9 months of history before 2018-01-01. Weights are constant +1 GRNB and -1 AGG at every month-end. If either price is missing on a date, return zero weights.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review green-bond-premium-spread-nanayakkara-2019 --match yes` (or `--match no --note "..."`)
