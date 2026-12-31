# South African Day-of-the-Week Effect: Buy into Monday-Tuesday Weakness (`weekday-skip-mon-tue-eza-darrat-2013`)

- Outcome: **published** on 2026-12-31 (AI-generated, unverified)
- Paper: Seasonal Anomalies: A Closer Look at the Johannesburg Stock Exchange (Ali F. Darrat, 2013). https://doi.org/10.7903/cmr.10629
- Found by: openalex (`doi:10.7903/cmr.10629`); text used: full text (https://web.archive.org/web/2id_/https://cmr-journal.org/article/download/10629/pdf), read in memory, references and proofs removed (3,763 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper's day-of-the-week finding and the trading use the authors suggest for it need only daily closing prices, and a liquid South African equity ETF is a close proxy for their Johannesburg market index.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Data section, p. 158); our own choice: EZA as proxy; all-or-nothing long position
- Rule 2: found in the paper (Empirical Results, p. 161); our own choice: Holding through Friday's close
- Rule 3: found in the paper (Empirical Results, p. 161); our own choice: Order timing under the next-close execution and use of the NYSE calendar

## Notes from extraction to coding
Determine the weekdays of sessions t+1 and t+2 from the calendar alone, not from future prices. Take the business days after t and skip the scheduled NYSE holidays, computed by rule:
- New Year's Day: a Sunday holiday moves to Monday; a Saturday one is not observed.
- Martin Luther King Day: third Monday of January.
- Presidents' Day: third Monday of February.
- Good Friday: Easter Sunday minus 2 days, using the Gregorian computus.
- Memorial Day: last Monday of May.
- Juneteenth: from 2022.
- Independence Day.
- Labor Day: first Monday of September.
- Thanksgiving: fourth Thursday of November.
- Christmas.

For Juneteenth, July 4 and Christmas, a Saturday holiday is observed on Friday and a Sunday holiday on Monday. Unscheduled closures can be ignored. The target is w = 1.0 if weekday(t+2) is in {2, 3, 4} (Monday = 0), else 0.0. Return the target on every decision date, including the first.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review weekday-skip-mon-tue-eza-darrat-2013 --match yes` (or `--match no --note "..."`)
