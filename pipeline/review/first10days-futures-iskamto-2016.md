# First 10 Trading Days of the Month across Futures Markets (`first10days-futures-iskamto-2016`)

- Outcome: **published** on 2026-12-31 (AI-generated, unverified)
- Paper: Anomaly Pasar Pada Bursa Efek Indonesia (Dedi Iskamto, 2016). https://jtmb.ejournal.unri.ac.id/index.php/JTMB/article/download/3013/2945
- Found by: openalex (`title:anomaly pasar pada bursa efek indonesia#first-10-days-effect-across-futures-markets`); text used: full text (https://jtmb.ejournal.unri.ac.id/index.php/JTMB/article/download/3013/2945), read in memory
- One of several strategies in this paper: First-10-days effect across futures markets: Apply the same rule to a diversified futures set (ES=F, ZN=F, CL=F, GC=F, ZC=F, ZS=F, LE=F, 6E=F, 6J=F), rebalanced daily: equal-weight long during the first 10 sessions of each month and flat otherwise.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper defines a testable calendar rule, separating the first 10 trading days of each month from all other days, on Indonesia's LQ45 index. This entry applies that window unchanged to a diversified set of futures, although the paper itself found no significant effect in its own market.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: our own choice: The nine futures markets, equal weighting and 100% gross exposure; the paper uses only the LQ45 index.
- Rule 2: found in the paper (Definisi Operasional, p. 392); our own choice: Counting sessions on the NYSE calendar.
- Rule 3: found in the paper (Tinjauan Pustaka, p. 391); our own choice: Turning the hypothesis into a long-in-window, flat-otherwise position.
- Rule 4: our own choice: Execution timing needed to earn the close-to-close returns of the window sessions.
- Rule 5: our own choice: Trading only on entry and exit.

## Notes from extraction to coding
Determining whether d is the last (k = N) or second-to-last (k = N-1) NYSE session of its month requires knowing which later weekdays in the month are sessions. Do not look at future data. Build the NYSE holiday calendar from its rules with pandas and math:
- New Year's Day: a Sunday holiday moves to Monday; a Saturday holiday is not observed.
- MLK Day, Presidents' Day, Good Friday, Memorial Day.
- Juneteenth from 2022.
- Independence Day, Labor Day, Thanksgiving, Christmas, with the usual weekend observance.
- One-off closures such as 2018-12-05 and 2025-01-09.

Then k is the number of sessions in d's month up to and including d (from the calendar or the history index). N - k is the number of remaining weekdays in the month that are not holidays.

The target state is long if k <= 8 or N - k <= 1. Compare it with the current holdings: if it is flat and should be long, set 1/9 in each future. If it is long and should be flat, set all to 0. Otherwise return no change. On the first decision, enter immediately if the state is long. If a future has no price on d, give it weight 0 and leave the others at 1/9.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review first10days-futures-iskamto-2016 --match yes` (or `--match no --note "..."`)
