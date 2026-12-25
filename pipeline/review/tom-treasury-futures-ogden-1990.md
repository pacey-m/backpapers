# Turn-of-the-Month in US Treasury Futures (`tom-treasury-futures-ogden-1990`)

- Outcome: **published** on 2026-12-25 (AI-generated, unverified)
- Paper: Turn-of-Month Evaluations of Liquid Profits and Stock Returns: A Common Explanation for the Monthly and January Effects (Joseph P. Ogden, 1990). https://doi.org/10.1111/j.1540-6261.1990.tb02435.x
- Found by: openalex (`doi:10.2307/2328723#turn-of-month-in-treasury-futures`); text used: abstract only (no open full text)
- One of several strategies in this paper: Turn-of-month in Treasury futures: Apply the same calendar window (last session of the month plus the first three of the next) to US Treasury futures, long ZF=F, ZN=F and ZB=F in equal weights with 100% total notional and flat otherwise, checked daily. This tests whether month-end payment flows also lift government bonds.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The turn-of-month calendar window can be tested directly on daily Treasury futures prices. It trades a different asset class from the stock-index main entry, although applying it to government bonds is our extension of the paper.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
The strategy only sees history up to d, so compute the next two NYSE sessions from calendar rules in code; do not infer them from the price index. Skip weekends and these holidays:
- New Year's Day: moved to Monday if it falls on Sunday; not observed if it falls on Saturday.
- Martin Luther King Day: third Monday of January.
- Presidents' Day: third Monday of February.
- Good Friday: from the Gregorian Easter computation.
- Memorial Day: last Monday of May.
- Juneteenth: from 2022.
- Independence Day.
- Labor Day: first Monday of September.
- Thanksgiving: fourth Thursday of November.
- Christmas.

Juneteenth, Independence Day and Christmas move to Friday if on Saturday and to Monday if on Sunday. Unscheduled closures (for example 2018-12-05 and 2025-01-09) need not be anticipated.

s is in the window if it is the last NYSE session of its month, or among the first three NYSE sessions of its month.

Decide entry and exit from whether positions are currently held. If the first decision date already has s inside the window and the portfolio is flat, enter then.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review tom-treasury-futures-ogden-1990 --match yes` (or `--match no --note "..."`)
