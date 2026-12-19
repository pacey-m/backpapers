# Greek First-Fortnight Effect (GREK) (`first-fortnight-greece-grek-vasileiou-2015`)

- Outcome: **published** on 2026-12-19 (AI-generated, unverified)
- Paper: Does the financial crisis influence the month and the trading month effects? Evidence from the Athens Stock Exchange (Evangelos Vasileiou, Aristeidis Samitas, 2015). https://doi.org/10.1108/sef-01-2014-0002
- Found by: openalex (`doi:10.1108/sef-01-2014-0002#greek-first-fortnight-effect`); text used: abstract only (no open full text)
- One of several strategies in this paper: Greek first-fortnight effect: Daily rule on GREK: long during the first half of each calendar month (trading days 1-10) and in cash otherwise, testing the trading-month effect.
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The first-fortnight (trading-month) effect can be traded as a daily calendar rule on the Greece ETF GREK. Only the abstract is available, so the fortnight definition and the exposure are standard assumptions.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Compute trading-day-of-month index from the session calendar of the price history. The weight is 1.0 if the decision session is the second-to-last session of its month, or a session with index 1..8 in its month (the last session of the month is excluded since it would be handled by... ) -- precisely: weight 1.0 on decision sessions that are the second-to-last session of a month, the last session of a month, and trading days 1-8; weight 0 on trading days 9 through the third-to-last session. This means a long from the last session's close through trading day 10's close. Note: when the last session of the month is the decision date, the weight 1.0 fills at the next session's close, which is trading day 1; the second-to-last decision fills at the last session's close. Both are in the long window. Warm-up needs only the current month's calendar.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review first-fortnight-greece-grek-vasileiou-2015 --match yes` (or `--match no --note "..."`)
