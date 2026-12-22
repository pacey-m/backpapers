# Intra-Quarter Months on E-mini S&P 500 Futures (`intra-quarter-month-es-futures-alves-2014`)

- Outcome: **published** on 2026-12-22 (AI-generated, unverified)
- Paper: Evidence for the seasonality of European equity fund performance (Carlos Francisco Ferreira Alves, 2014). https://doi.org/10.1080/13504851.2014.914137
- Found by: openalex (`doi:10.1080/13504851.2014.914137#intra-quarter-months-on-euro-stoxx-futures`); text used: abstract only (no open full text)
- One of several strategies in this paper: Intra-quarter months on Euro Stoxx futures: Hold long FESX-like exposure via ES=F-style equity index futures (use NQ=F or ES=F) only in months 2 and 3 of each quarter, flat in the first month; monthly rebalance.
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract's intra-quarter pattern (weak first month of each quarter) can be traded as a calendar rule on E-mini S&P 500 futures. It differs from the main entry, which uses a European ETF, by trading a US equity-index future.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Month-end decision date: look at the calendar month of the decision date. Weight 1.0 if the month is in {1,2,4,5,7,8,10,11}, else 0. Long only, no leverage. A roll is handled by the engine.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review intra-quarter-month-es-futures-alves-2014 --match yes` (or `--match no --note "..."`)
