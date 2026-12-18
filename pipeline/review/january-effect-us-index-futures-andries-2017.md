# January Effect on US Equity Index Futures (`january-effect-us-index-futures-andries-2017`)

- Outcome: **published** on 2026-12-18 (AI-generated, unverified)
- Paper: DO SEASONAL ANOMALIES STILL EXIST IN CENTRAL AND EASTERN EUROPEAN COUNTRIES? A CONDITIONAL VARIANCE APPROACH (Alin Marius Andrieş, Iulian Ihnatov, Nicu Sprincean, 2017). https://EconPapers.repec.org/RePEc:rjr:romjef:v::y:2017:i:4:p:60-83
- Found by: openalex (`title:do seasonal anomalies still exist in central and eastern european countries a conditional variance approach#january-effect-on-equity-index-futures`); text used: open-access PDF (http://www.ipe.ro/rjef/rjef4_17/rjef4_2017p60-83.pdf), read in memory
- One of several strategies in this paper: January effect on equity-index futures: Long ES=F, NQ=F, RTY=F equal weight only during January (enter at the last December session, exit at the last January session), monthly rebalance; applies the January-effect rule to developed-market equity index futures.
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The paper documents a January effect in CEE equity indices; the rule can be tested on developed-market equity index futures (ES, NQ, RTY) with daily futures prices, as a calendar rule held only during January, giving a distinct strategy from the main entry.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Invest only when the decision date falls in December (last session of the month): weights 1/3 each. On the last session of January go to 0. On other month-ends hold 0. Futures weights are notional exposure.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review january-effect-us-index-futures-andries-2017 --match yes` (or `--match no --note "..."`)
