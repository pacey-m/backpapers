# May-Long / November-Short Seasonal on Industrial Commodity Futures (`may-nov-seasonal-commodity-borowski-2015`)

- Outcome: **published** on 2026-12-18 (AI-generated, unverified)
- Paper: Analysis of Selected Seasonality Effects in Market of Rubber Future Contracts Quoted on Tokyo Commodity Exchange (Krzysztof Borowski, 2015). https://doi.org/10.5539/ijef.v7n9p15
- Found by: openalex (`doi:10.5539/ijef.v7n9p15`); text used: open-access PDF (http://www.ccsenet.org/journal/index.php/ijef/article/download/52591/28113), read in memory
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The paper's strongest result is a month-of-year effect in rubber futures (positive in May, negative in November). Rubber is not in the engine's futures list, so it is tested as a proxy on industrial-commodity futures with low confidence.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Decide on the last session of month m using the calendar month of the next session (m+1). Return weights 0 for the other months. No price signals are needed; just a calendar rule with rebalance M.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review may-nov-seasonal-commodity-borowski-2015 --match yes` (or `--match no --note "..."`)
