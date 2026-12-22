# January Weekday Pattern on Indonesia ETF (EIDO) (`january-weekday-eido-hendrawaty-2019`)

- Outcome: **published** on 2026-12-22 (AI-generated, unverified)
- Paper: Testing of January Effect, the Day of the Week Effect, and Size Effect: a Study of LQ45 Stocks in Indonesia Stock Exchange (Ernie Hendrawaty, R.A. Fiska Huzaimah, 2019). https://doi.org/10.15294/jdm.v10i2.20620
- Found by: openalex (`doi:10.15294/jdm.v10i2.20620#january-weekday-pattern-on-eido`); text used: abstract only (open-access PDF: HTTP 404 for https://journal.unnes.ac.id/nju/index.php/jdm/article/download/20620/10056)
- One of several strategies in this paper: January weekday pattern on EIDO: Trade the iShares MSCI Indonesia ETF (EIDO) only in January, going long on the weekdays that are strongest historically and flat otherwise, with daily rebalancing.
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. Only the abstract is available. It says the day-of-week pattern is concentrated in January, so I implemented a January-only long rule on EIDO for the Wednesday-to-Friday returns. This is a different signal family from the main size/January-regression entry. The paper's actual strongest days are unknown, so they are assumed.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use the next session's calendar month to test January (the trade fills there). Weekday refers to the decision date. Holidays are not adjusted for; if a decision date is Tue-Thu, the weight is 1. EIDO has traded since 2010, so history is sufficient.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review january-weekday-eido-hendrawaty-2019 --match yes` (or `--match no --note "..."`)
