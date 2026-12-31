# Pre-Holiday Effect in South African Equities (`pre-holiday-eza-lobao-2018`)

- Outcome: **published** on 2026-12-31 (AI-generated, unverified)
- Paper: Are African Stock Markets Inefficient? New Evidence on Seasonal Anomalies (Júlio Lob�ão, 2018). https://doi.org/10.2478/saeb-2018-0023
- Found by: openalex (`doi:10.2478/saeb-2018-0023#pre-holiday-effect-on-eza`); text used: full text (https://saeb.feaa.uaic.ro/index.php/saeb/article/download/1095/126), read in memory, references and proofs removed (9,635 characters)
- One of several strategies in this paper: Pre-holiday effect on EZA: Long EZA from the close before each NYSE holiday for one session, and in cash otherwise. Daily rebalance, using NYSE holidays as a proxy for the paper's local-holiday effect.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper defines a pre-holiday effect (returns in the session just before each country's national holidays), which can be traded with daily prices. South African holidays can be reconstructed from the calendar, and EZA is a long-running proxy for the paper's South African index.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 4, discussion of Table 11); our own choice: The paper says national holidays but lists no dates; the South African dates, the Sunday rule and the specially declared holidays are our reconstruction.
- Rule 2: found in the paper (Section 3, Pre-holiday effect); our own choice: Skipping pre-holiday dates that are not NYSE sessions.
- Rule 3: found in the paper (Section 3, Pre-holiday effect); our own choice: Trading EZA at 100% of NAV with the engine's execution timing.
- Rule 4: found in the paper (Section 4, after Table 11); our own choice: Staying in cash on all other days.

## What a second reading of the paper found
Sent back for correction before the code was written.

- The rules add specially declared holidays only from 2019. The paper uses South Africa's national holidays, so earlier declared days in the backtest are missing: 2004-04-14, 2006-03-01, 2008-05-02, 2009-04-22, 2011-05-18, 2011-12-27, 2014-05-07, 2016-08-03 and 2016-12-27. Add them (dates from my own knowledge). (the paper: "before the national holidays of each one of the countries")

## Notes from extraction to coding
Compute both calendars in code, using only the date (no price information).

Easter: use the anonymous Gregorian computus. Good Friday is Easter - 2 days and Family Day is Easter + 1 day.

South African holidays: generate them for the year of t and the following year, so that the 31 December pre-holiday session for 1 January is found. Add the full list of declared dates in rule 1. The pre-holiday set is, for each holiday H, the latest date before H that is a weekday and not an SA holiday.

NYSE holidays (needed to find the next two sessions after t):
- New Year's Day: Sunday moves to Monday; a Saturday New Year's Day is not observed, and 31 December stays open.
- MLK Day: third Monday of January.
- Presidents' Day: third Monday of February.
- Good Friday.
- Memorial Day: last Monday of May.
- Juneteenth: from 2022.
- Independence Day: 4 July.
- Labor Day: first Monday of September.
- Thanksgiving: fourth Thursday of November.
- Christmas: 25 December.
- For Juneteenth, Independence Day and Christmas, a Saturday holiday is observed on Friday and a Sunday holiday on Monday.
- Extra closures: 2018-12-05 and 2025-01-09.

On each daily call, let s1 and s2 be the next two NYSE sessions after t. Return {EZA: 1.0} if s2 is in the pre-holiday set, else {EZA: 0.0}. No price lookback is needed.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review pre-holiday-eza-lobao-2018 --match yes` (or `--match no --note "..."`)
