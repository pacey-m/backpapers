# January Effect in Central and Eastern Europe (Poland ETF) (`january-effect-cee-poland-andries-2017`)

- Outcome: **published** on 2026-12-18 (AI-generated, unverified)
- Paper: DO SEASONAL ANOMALIES STILL EXIST IN CENTRAL AND EASTERN EUROPEAN COUNTRIES? A CONDITIONAL VARIANCE APPROACH (Alin Marius Andrieş, Iulian Ihnatov, Nicu Sprincean, 2017). https://EconPapers.repec.org/RePEc:rjr:romjef:v::y:2017:i:4:p:60-83
- Found by: openalex (`title:do seasonal anomalies still exist in central and eastern european countries a conditional variance approach`); text used: open-access PDF (http://www.ipe.ro/rjef/rjef4_17/rjef4_2017p60-83.pdf), read in memory
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The paper's only seasonal rule it finds profitable after costs is the January effect, which can be tested with daily prices of a Poland country ETF (the only liquid CEE ETF with a continuous history). Missing details are filled with standard choices and documented.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
On each month-end decision date: if the date is in December, return EPOL weight 1.0; otherwise return 0.0 (this covers the January month-end exit and all other months). Use the calendar month of the decision date's session, not of the execution date.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review january-effect-cee-poland-andries-2017 --match yes` (or `--match no --note "..."`)
