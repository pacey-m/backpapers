# G10 Carry with Dollar-Unwind Filter (`dollar-carry-unwind-filter-mckinnon-2010`)

- Outcome: **published** on 2026-12-21 (AI-generated, unverified)
- Paper: THE GLOBAL CREDIT CRISIS AND CHINA'S EXCHANGE RATE (Ronald I. McKinnon, BRIAN LEE, Yi David Wang, 2010). https://doi.org/10.1142/s0217590810003705
- Found by: openalex (`doi:10.1142/s0217590810003705`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract is a policy analysis, but it describes a testable mechanism: a dollar carry trade that unwinds into a sharp dollar rally. I implemented a G10 carry strategy with a dollar-unwind exit filter, from the abstract only.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Check the sign convention of the interest-rate difference supplied by the engine, which should be the rate of the base minus the rate of the quote. For the dollar-strength average, use +log return for USD_xxx pairs and -log return for xxx_USD pairs. Stay flat if there is insufficient history.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review dollar-carry-unwind-filter-mckinnon-2010 --match yes` (or `--match no --note "..."`)
