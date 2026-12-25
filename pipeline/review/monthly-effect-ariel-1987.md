# Monthly Effect: Stocks Only in the First Half of the Trading Month (`monthly-effect-ariel-1987`)

- Outcome: **published** on 2026-12-25 (AI-generated, unverified)
- Paper: A monthly effect in stock returns (Robert A. Ariel, 1987). https://doi.org/10.1016/0304-405x(87)90066-3
- Found by: openalex (`doi:10.1016/0304-405x(87)90066-3`); text used: abstract only (no open full text)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper documents a calendar effect in US stock index returns that needs only daily closes and the exchange calendar. It can be traded with SPY as a timing rule that is out of the market more than half the time.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Build the NYSE calendar inside the strategy with pandas/numpy only. Holidays:
- New Year's Day: a Sunday holiday moves to Monday; a Saturday one is not observed on the preceding Friday.
- MLK Day: third Monday of January.
- Presidents' Day: third Monday of February.
- Good Friday: compute Easter arithmetically.
- Memorial Day: last Monday of May.
- Juneteenth: from 2022.
- Independence Day.
- Labor Day: first Monday of September.
- Thanksgiving: fourth Thursday of November.
- Christmas.

For Juneteenth, Independence Day and Christmas, a Saturday holiday is observed on Friday and a Sunday holiday on Monday. Also exclude the special closures 2018-12-05 and 2025-01-09.

Half-day sessions count as normal sessions. To classify session t+2, find the next two calendar sessions after the decision date. It is in the window if it is the last session of its month, or if its ordinal within its month is 8 or less. Count the ordinal from the generated calendar, not from the price history, so the first decision is correct even with partial history. No price lookback is needed. Return the 0 or 1 target on every date.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review monthly-effect-ariel-1987 --match yes` (or `--match no --note "..."`)
