# Monday Effect in Australian Resource Stocks (BHP and Rio Tinto) (`monday-long-ewa-liu-2010`)

- Outcome: **published** on 2027-01-01 (AI-generated, unverified)
- Paper: Day-of-the-week effects: another evidence from top 50 Australian stocks (Benjamín Liu, Bin Li, 2010). http://hdl.handle.net/10072/35064
- Found by: openalex (`title:day of the week effects another evidence from top 50 australian stocks`); text used: full text (https://research-repository.griffith.edu.au/bitstreams/377a727c-81fa-5891-b229-207348868e5a/download), read in memory, references and proofs removed (5,049 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper's main finding is a positive Monday effect in a few large Australian materials and energy stocks, which can be traded with daily closes. Two of the six significant names, BHP and Rio Tinto, have long-running US listings that serve as proxies.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 4, discussion of Table 3); our own choice: Restricting to BHP and RIO among the six, and equal weighting
- Rule 2: found in the paper (Section 4, Empirical Approaches); our own choice: Turning the Monday return measurement into a buy and sell timing rule
- Rule 3: found in the paper (Section 4, Empirical Approaches); our own choice: Skipping weeks with a Monday holiday
- Rule 4: found in the paper (Section 5, Conclusion); our own choice: Long only, no filter or stop, idle capital in cash

## Notes from extraction to coding
Build the scheduled NYSE holiday calendar with pandas.tseries.holiday: New Year's Day (a Sunday holiday moves to Monday; a Saturday one is not observed), Martin Luther King Day, Presidents' Day, Good Friday, Memorial Day, Juneteenth (from 2022), Independence Day, Labor Day, Thanksgiving and Christmas (the last three fixed-date holidays use nearest-workday observance, apart from New Year's Day). The next sessions are the next weekdays not in this calendar. Do not use future price dates. Unscheduled closures can be ignored. Return explicit weights on every call (zeros when flat). The decision is normally taken on Thursday, or on Wednesday when Friday is a holiday.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review monday-long-ewa-liu-2010 --match yes` (or `--match no --note "..."`)
