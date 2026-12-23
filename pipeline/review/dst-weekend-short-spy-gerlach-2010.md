# Short SPY over the Daylight Saving Time Change Weekend (`dst-weekend-short-spy-gerlach-2010`)

- Outcome: **published** on 2026-12-23 (AI-generated, unverified)
- Paper: DAYLIGHT AND INVESTOR SENTIMENT: A SECOND LOOK AT TWO STOCK MARKET BEHAVIORAL ANOMALIES (Jeffrey R. Gerlach, 2010). https://doi.org/10.1111/j.1475-6803.2010.01275.x
- Found by: openalex (`doi:10.1111/j.1475-6803.2010.01275.x`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract describes the DST-weekend anomaly (weak Monday returns after clock changes) and the SAD seasonal effect. The DST-weekend effect can be traded with SPY on daily closes, so I implemented it as a short around the clock-change weekends.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
The rules contain a draft sentence about covering on Tuesday; ignore it and use the 'Resolved choice' rule. The weight is -1.0 on the Thursday decision date before each DST Sunday and 0 on all other days, including the Friday decision date, so the position is held from Friday close to Monday close. Compute the DST Sundays from the calendar (second Sunday of March, first Sunday of November). If Thursday or Friday is not a session, use the last session before the weekend as the Friday and the one before it as the Thursday. If the Friday is the last session of the history window, skip.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review dst-weekend-short-spy-gerlach-2010 --match yes` (or `--match no --note "..."`)
