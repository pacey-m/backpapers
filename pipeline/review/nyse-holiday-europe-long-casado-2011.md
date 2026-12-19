# Long Europe over NYSE-Only Holidays After an Up US Day (`nyse-holiday-europe-long-casado-2011`)

- Outcome: **published** on 2026-12-19 (AI-generated, unverified)
- Paper: The effect of US holidays on the European markets: when the cat’s away… (Jorge Casado, Luis Muga, Rafael Santamaría Aquilué, 2011). https://doi.org/10.1111/j.1467-629x.2011.00460.x
- Found by: openalex (`doi:10.1111/j.1467-629x.2011.00460.x`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract describes a testable calendar rule: go long European equities over NYSE-only holidays, especially after a positive NYSE close the day before. The CME futures list has no European index futures, so I use a US-listed Europe ETF held across the holiday with intraday decision times.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Find holidays by comparing consecutive NYSE session dates and checking for missing weekdays in between. Skip gaps where the missing weekday is Good Friday, Dec 25 or Jan 1. Gaps caused by one-off closures, such as national days of mourning, count as holidays too; European markets were open on those days. For the signal, compare SPY's price at the 15:59 bar with the previous session's close. Exit at close-1 of the next session. Do not open any positions on other days.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review nyse-holiday-europe-long-casado-2011 --match yes` (or `--match no --note "..."`)
