# ADR Turn-of-the-Month Basket (`adr-turn-of-month-lobao-2019`)

- Outcome: **published** on 2026-12-18 (AI-generated, unverified)
- Paper: Seasonal anomalies in the market for American depository receipts (Júlio Lob�ão, 2019). https://doi.org/10.1108/jefas-09-2018-0088
- Found by: openalex (`doi:10.1108/jefas-09-2018-0088#adr-turn-of-month`); text used: abstract only (open-access PDF: HTTP 403 for https://www.emerald.com/insight/content/doi/10.1108/JEFAS-09-2018-0088/full/pdf?title=seasonal-anomalies-in-the-market-for-american-depository-receipts)
- One of several strategies in this paper: ADR turn-of-month: Long the same ADR basket from the last session of a month through the third session of the next month, in cash otherwise; daily rebalancing.
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The turn-of-month effect on ADRs can be tested with daily adjusted closes of a fixed ADR basket. Only the abstract is available, so the basket and the window follow the stated rule, with assumptions noted.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Identify month boundaries from the session calendar of the price index. Decision dates with weight 0.25: the penultimate session of each month, the last session, session 1 and session 2 of the next month. All other decision dates have weight 0. Since execution is at the next close, this yields a holding from the last session's close to the third session's close. All four tickers have history from before 2016.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review adr-turn-of-month-lobao-2019 --match yes` (or `--match no --note "..."`)
