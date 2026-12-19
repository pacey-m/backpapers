# Day-of-the-Week Effect in G10 Currency Pairs (Indian rupee study proxy) (`dow-fx-g10-kumar-2016`)

- Outcome: **failed** on 2026-12-19 (AI-generated, unverified)
- Paper: Do the calendar anomalies still exist? Evidence from Indian currency market (Satish Kumar, Rajesh Pathak, 2016). https://doi.org/10.1108/mf-05-2015-0146
- Found by: openalex (`doi:10.1108/mf-05-2015-0146`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract describes a day-of-week effect (positive returns Monday to Wednesday, negative Thursday and Friday) in currency pairs. This can be tested with G10 daily pairs, with the rupee replaced by USD-quoted majors.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Weight depends only on the weekday of the decision date: Mon/Thu/Fri -> (+1/3, +1/3, -1/3) for (EUR_USD, GBP_USD, USD_JPY); Tue/Wed -> the negative of that. Trade costs are incurred at each sign flip.

## Validation
- Code attempts: 2 (passed on the first try: no)
- Attempt 1 failed: validation: validation did not finish within 900 s; weights() is too slow or never returns
- Attempt 2 failed: validation: validation did not finish within 900 s; weights() is too slow or never returns

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review dow-fx-g10-kumar-2016 --match yes` (or `--match no --note "..."`)
