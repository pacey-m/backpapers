# Halloween Effect on a Developed and Emerging Country ETF Basket (`halloween-country-basket-schabek-2014`)

- Outcome: **published** on 2026-12-22 (AI-generated, unverified)
- Paper: 'Sell Not Only in May'. Seasonal Effects in Emerging and Developed Markets (Tomasz Schabek, Henrique Castro, 2014). https://doi.org/10.12775/dem.2017.001
- Found by: openalex (`doi:10.12775/dem.2017.001`); text used: abstract only (open-access PDF: GET https://apcz.umk.pl/czasopisma/index.php/DEM/article/download/DEM.2017.001/13524 failed: <urlopen error timed out>)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The Halloween (sell in May) effect is a calendar rule that can be tested with daily country ETF prices. Only the abstract was available, so the details are assumptions and confidence is low.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Decision on the last session of month m uses the calendar month of that date. Weights apply from the next session's close. Rebalance monthly only; hold weights between decisions. If an ETF has no price on a date, drop it and renormalise to 1/N of the available ones.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review halloween-country-basket-schabek-2014 --match yes` (or `--match no --note "..."`)
