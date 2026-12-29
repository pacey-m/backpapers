# Pre-Holiday Effect in ADRs (`pre-holiday-adr-lobao-2019`)

- Outcome: **published** on 2026-12-29 (AI-generated, unverified)
- Paper: Seasonal anomalies in the market for American depository receipts (Júlio Lob�ão, 2019). https://doi.org/10.1108/jefas-09-2018-0088
- Found by: openalex (`doi:10.1108/jefas-09-2018-0088`); text used: full text (https://revistas.esan.edu.pe/index.php/jefas/article/download/72/55), read in memory, references and proofs removed (9,673 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper's strongest finding, higher ADR returns in the session before eight named US holidays, depends only on the calendar and daily closes. The ADR indices can be approximated with liquid international-equity ETFs.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 3, Data and methodology, p. 247); our own choice: ETF proxies and equal weighting of the four indices
- Rule 2: found in the paper (Section 4.1, discussion of Table IX, p. 256)
- Rule 3: our own choice: Holiday date and weekend observance rules, taken from the NYSE calendar
- Rule 4: found in the paper (Section 3, p. 247); our own choice: Order timing needed to earn the pre-holiday session's close-to-close return
- Rule 5: found in the paper (Section 4.1, discussion of Table IX, p. 256); our own choice: Cash on all other days, with no short leg

## Notes from extraction to coding
Compute holidays in code for any year (Easter by the Gregorian computus). To find the next two sessions after the decision date t, step through weekdays and skip NYSE closures: the eight holidays as observed, plus Martin Luther King Day (third Monday of January) and, from 2022, Juneteenth (June 19, Friday before if Saturday, Monday after if Sunday). These two are closures only, never signals. When January 1 is a Saturday, December 31 is an open session.

Define the set of pre-holiday sessions as, for each of the eight holidays, the last session strictly before its observed date (for a Saturday January 1, strictly before January 1). Remember that next year's New Year's Day makes late December sessions pre-holiday.

If s1 and s2 are the next two sessions after t, return the invested weights when s2 is a pre-holiday session, otherwise all zeros. Do not use the price index to look ahead. Unscheduled closures (for example 2018-12-05 and 2025-01-09) need no special handling.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review pre-holiday-adr-lobao-2019 --match yes` (or `--match no --note "..."`)
