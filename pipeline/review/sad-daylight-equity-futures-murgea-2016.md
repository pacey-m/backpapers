# SAD Daylight Calendar on US Equity Index Futures (`sad-daylight-equity-futures-murgea-2016`)

- Outcome: **published** on 2026-12-20 (AI-generated, unverified)
- Paper: Seasonal affective disorder and the Romanian stock market (Aurora Murgea, 2016). https://doi.org/10.1080/1331677x.2016.1164924
- Found by: openalex (`doi:10.1080/1331677x.2016.1164924#sad-calendar-on-equity-index-futures`); text used: abstract only (open-access PDF: HTTP 403 for https://www.tandfonline.com/doi/pdf/10.1080/1331677X.2016.1164924?needAccess=true&role=button)
- One of several strategies in this paper: SAD calendar on equity index futures: Short ES=F, NQ=F and YM=F (equal weight, total gross 1) from 23 Sep to 20 Dec, long from 21 Dec to 20 Mar, flat otherwise; daily rebalance.
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The SAD daylight-season calendar rule can be built from daily prices. Applying it to US equity index futures gives a distinct instrument set from the existing ETF-based entry for this paper.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use month and day of the decision date only. The 23 Sep to 20 Dec window is short and 21 Dec to 20 Mar is long, with both ends inclusive. Weights are set from the decision-date calendar and executed at the next close by the engine.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review sad-daylight-equity-futures-murgea-2016 --match yes` (or `--match no --note "..."`)
