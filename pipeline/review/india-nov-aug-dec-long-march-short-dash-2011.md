# Indian Month-of-Year Effect: Long Aug/Nov/Dec, Short March (`india-nov-aug-dec-long-march-short-dash-2011`)

- Outcome: **published** on 2026-12-21 (AI-generated, unverified)
- Paper: SEASONALITY AND MARKET CRASHES IN INDIAN STOCK MARKETS (Mihir Dash, Mohit Sabharwal, Anirban Dutta, 2011). https://doi.org/10.2139/ssrn.1785112
- Found by: openalex (`doi:10.2139/ssrn.1785112`); text used: open-access PDF (https://www.macrothink.org/journal/index.php/ajfa/article/download/997/1046), read in memory
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The paper reports month-of-year seasonality in the Sensex (strong Aug, Nov and Dec, weak March). This can be traded as a calendar rule on a US-listed India ETF, with documented deviations.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
On each month-end decision date, look at the calendar month of the next session (the month being entered). Do not use the current month. Weights are 0 outside Aug, Nov, Dec and March. Take INDA data from the first available date, since it has traded since 2012.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review india-nov-aug-dec-long-march-short-dash-2011 --match yes` (or `--match no --note "..."`)
