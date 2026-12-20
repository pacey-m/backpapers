# Halloween Effect in Agricultural Futures (long winter, short summer) (`halloween-agri-futures-arendas-2017`)

- Outcome: **published** on 2026-12-20 (AI-generated, unverified)
- Paper: The Halloween effect on the agricultural commodities markets (Peter Árendáš, 2017). https://doi.org/10.17221/45/2016-agricecon
- Found by: openalex (`doi:10.17221/45/2016-agricecon`); text used: open-access PDF (https://www.agriculturejournals.cz/publicFiles/45_2016-AGRICECON.pdf), read in memory
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The Halloween effect is a calendar rule that can be tested with CME agricultural futures, which are in the engine's list. The paper's best-supported commodities (corn, soybeans, soybean oil, cotton, coffee, soybean meal) all have futures available.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Month-end decision dates only. Weight depends on the calendar month of the decision date: Oct-Mar means +1/6 on each of the six futures, Apr-Sep means -1/6 on each. Use front-contract futures (e.g. ZC=F). No signal warm-up is needed.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review halloween-agri-futures-arendas-2017 --match yes` (or `--match no --note "..."`)
