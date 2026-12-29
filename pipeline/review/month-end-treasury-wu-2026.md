# Month-End Treasury Rally: Last Three Trading Days (`month-end-treasury-wu-2026`)

- Outcome: **published** on 2026-12-29 (AI-generated, unverified)
- Paper: Can Flow Beat the Date? Date, Dose and the Month-End Treasury Rally (Austin Wu, 2026). https://doi.org/10.5281/zenodo.25699637
- Found by: openalex (`doi:10.5281/zenodo.25699637`); text used: full text (https://zenodo.org/records/25699638/files/Supplement.pdf), read in memory, references and proofs removed (782 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper's main tradable rule, holding a Treasury ETF over the last three trading days of each month, needs only the trading calendar and daily prices of IEF. The flow-timed rule it is compared with needs auction and index-extension data that we do not have.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: 0.95, annual return: None, annual vol: None
- Where: Supplement Table S9, Panel A (also the abstract): calendar rule in IEF, last three days, 1 bp per one-way trade, Sharpe above cash, August 2005 to December 2026.

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Supplement S16, text before Table S17 notes)
- Rule 2: found in the paper (Supplement S14, description of the calendar rule abroad)
- Rule 3: found in the paper (Supplement S6, text on the calendar flag); our own choice: The decision-date shift is only our translation of the holding window to next-close execution.
- Rule 4: found in the paper (Supplement S16, Table S17); our own choice: The estimate of the share of time out of the market is ours.

## Notes from extraction to coding
The function must not infer the month's last sessions from future price rows. Build the NYSE calendar deterministically with pandas and math.

Regular holidays:
- New Year's Day: a Sunday holiday moves to Monday. A Saturday holiday is NOT moved to the preceding Friday (2021-12-31 was a session).
- MLK Day: third Monday of January.
- Presidents Day: third Monday of February.
- Good Friday: compute Easter and subtract two days.
- Memorial Day: last Monday of May.
- Juneteenth: from 2022.
- Independence Day.
- Labor Day: first Monday of September.
- Thanksgiving: fourth Thursday of November.
- Christmas.
- For Juneteenth, July 4 and Christmas, a Saturday holiday moves to Friday and a Sunday holiday to Monday.

One-off full closures announced before the date: 2018-12-05 and 2025-01-09. Half days count as sessions.

Return 'no change' when the current position already equals the target. On the first decision, apply the target rule directly; entering part-way through a window is fine.

Check: with T as the last session of a month, decisions dated T-4, T-3 and T-2 give 1.0, and decisions dated T-1 and T give 0.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review month-end-treasury-wu-2026 --match yes` (or `--match no --note "..."`)
