# Friday-Only Long on a Central/Eastern Europe ETF (Romanian Friday Effect) (`friday-long-epol-tilica-2014`)

- Outcome: **published** on 2026-12-21 (AI-generated, unverified)
- Paper: Seasonality in the Romanian Stock Market: The-day-of-the-Week Effect (Elena Valentina Țilică, Dragoş Ştefan Oprea, 2014). https://doi.org/10.1016/s2212-5671(14)00543-7
- Found by: openalex (`doi:10.1016/s2212-5671(14)00543-7`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract describes a Friday effect (higher Friday returns) in Romanian stocks. It can be tested as a long-only Friday rule on a liquid US-listed Central/Eastern Europe ETF proxy using daily closes.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Weekday of the decision date drives the weights: Wednesday gives 1, all other days give 0. If a holiday shifts the sessions, a simple approach is to check that the next session is a Friday: weight 1 if the next session is a Thursday and the one after is a Friday, else 0. Two round trips of cost per week are not needed: one entry and one exit per week.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review friday-long-epol-tilica-2014 --match yes` (or `--match no --note "..."`)
