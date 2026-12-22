# Pakistan Month-of-Year Pattern (Long Apr/Jul, Short May/Jun) on Emerging Markets ETF (`pakistan-month-effect-em-naz-2024`)

- Outcome: **published** on 2026-12-22 (AI-generated, unverified)
- Paper: COVID-19 and Seasonality in Monthly Returns: a Firm Level Analysis of PSX (Farah Naz, Tooba Lutfullah, Kanwal Zahra, 2024). https://doi.org/10.2478/zireb-2024-0010
- Found by: openalex (`doi:10.2478/zireb-2024-0010`); text used: open-access PDF (https://sciendo.com/pdf/10.2478/zireb-2024-0010), read in memory
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The paper's firm- and index-level results point to a month-of-year pattern in Pakistani stocks (positive April and July, negative May and June). That pattern can be traded as a calendar rule on a free-data ETF proxy. FM has no Yahoo data, so the proxy is now EEM, which makes this a loose test.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Weights are set at each month-end for the next calendar month, using the month of the next session. EEM has traded since 2003, so there is enough history. Only trade at month-end.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review pakistan-month-effect-em-naz-2024 --match yes` (or `--match no --note "..."`)
