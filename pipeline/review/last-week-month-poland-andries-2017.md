# Last-Week-of-Month Effect on Polish Equities (EPOL) (`last-week-month-poland-andries-2017`)

- Outcome: **published** on 2026-12-18 (AI-generated, unverified)
- Paper: DO SEASONAL ANOMALIES STILL EXIST IN CENTRAL AND EASTERN EUROPEAN COUNTRIES? A CONDITIONAL VARIANCE APPROACH (Alin Marius Andrieş, Iulian Ihnatov, Nicu Sprincean, 2017). https://EconPapers.repec.org/RePEc:rjr:romjef:v::y:2017:i:4:p:60-83
- Found by: openalex (`title:do seasonal anomalies still exist in central and eastern european countries a conditional variance approach#last-week-of-month-effect-on-poland-etf`); text used: open-access PDF (http://www.ipe.ro/rjef/rjef4_17/rjef4_2017p60-83.pdf), read in memory
- One of several strategies in this paper: Last-week-of-month effect on Poland ETF: Long EPOL from the close of the last session before the final calendar week-of-month (days 22+ of the month roughly, week 5 = days 29+) to the next month's first session close, in cash otherwise; daily rebalancing with entry/exit dates. The paper finds significantly higher week-5 returns than week 1 in Romania, Hungary, Poland, the Czech Republic and Estonia.
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The paper finds higher week-5 (last days of month) returns in Poland, so a calendar rule that holds the Poland ETF (EPOL) over the month-end days and sits in cash otherwise can be built from daily closes alone.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use the decision date's calendar day-of-month: weight 1.0 if day >= 28, else 0. EPOL has traded since 2010, so the full history is available. Weights are all-or-nothing.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review last-week-month-poland-andries-2017 --match yes` (or `--match no --note "..."`)
