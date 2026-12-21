# Halloween Effect on US Equity Index Futures (`halloween-index-futures-haggard-2015`)

- Outcome: **published** on 2026-12-21 (AI-generated, unverified)
- Paper: Black cats or black swans? Outliers, seasonality in return distribution properties, and the Halloween effect (K. Stephen Haggard, Jeffrey Scott Jones, H. Douglas Witte, 2015). https://doi.org/10.1108/mf-07-2014-0190
- Found by: openalex (`doi:10.1108/mf-07-2014-0190`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract describes the Halloween effect (stocks do better from November to April than from May to October) across 37 countries. It can be traded directly with a simple calendar rule on US equity index futures.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
At each month-end decision, the month number of the decision date decides: months 10,11,12,1,2,3 -> long 0.25 each; else zero. Use only returns, not price levels, since futures prices are back-adjusted.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review halloween-index-futures-haggard-2015 --match yes` (or `--match no --note "..."`)
