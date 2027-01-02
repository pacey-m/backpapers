# Month-End Treasury Rally: Last Three Trading Days (`month-end-treasury-wu-2026`)

- Outcome: **published** on 2027-01-02 (AI-generated, unverified)
- Paper: Can Flow Beat the Date? Date, Dose and the Month-End Treasury Rally (Austin Wu, 2026). https://doi.org/10.5281/zenodo.25699637
- Found by: openalex (`doi:10.5281/zenodo.25699637`); text used: full text (https://zenodo.org/records/25699638/files/Supplement.pdf), read in memory, references and proofs removed (782 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper states and tests a calendar rule: hold the IEF Treasury ETF over the last three trading days of each month, otherwise cash. It needs only daily prices and the exchange calendar, on the author's own instrument.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: 0.95, annual return: None, annual vol: None
- Where: Supplement Table S9, Panel A (also Table S15): calendar rule in IEF, 1 bp per one-way trade, Sharpe ratio above cash, August 2005 to December 2026.

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Supplement, Table S9 notes)
- Rule 2: found in the paper (Supplement, Table S17 notes); our own choice: Position size of 100% of NAV without leverage.
- Rule 3: found in the paper (Supplement, Table S17 notes); our own choice: How decision dates map to fills at the next close, and counting sessions from the NYSE holiday calendar.
- Rule 4: found in the paper (Supplement, Section S14)

## Notes from extraction to coding
Do not infer month-end from the price index, because the sessions after D are not visible on date D. Generate NYSE sessions as weekdays minus holidays: New Year's Day (Monday if it falls on Sunday; no closure on 31 December if it falls on Saturday), Martin Luther King Day (third Monday of January), Presidents' Day (third Monday of February), Good Friday (two days before Easter Sunday), Memorial Day (last Monday of May), Juneteenth (from 2022, observed), Independence Day (observed), Labor Day (first Monday of September), Thanksgiving (fourth Thursday of November) and Christmas (observed). The unscheduled closures of 2018-12-05 and 2025-01-09 are not near a month-end and do not affect the window. Check: for December 2026 the IEF position earns the returns of 29, 30 and 31 December, so the targets of 1.0 are set on the decision dates 24, 28 and 29 December, and the target set on 30 December is 0. No price history or warm-up is needed.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review month-end-treasury-wu-2026 --match yes` (or `--match no --note "..."`)
