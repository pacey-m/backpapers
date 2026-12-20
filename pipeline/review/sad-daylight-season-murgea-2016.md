# Seasonal Affective Disorder Daylight Calendar Rule (`sad-daylight-season-murgea-2016`)

- Outcome: **published** on 2026-12-20 (AI-generated, unverified)
- Paper: Seasonal affective disorder and the Romanian stock market (Aurora Murgea, 2016). https://doi.org/10.1080/1331677x.2016.1164924
- Found by: openalex (`doi:10.1080/1331677x.2016.1164924`); text used: abstract only (open-access PDF: HTTP 403 for https://www.tandfonline.com/doi/pdf/10.1080/1331677X.2016.1164924?needAccess=true&role=button)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract describes a link between hours of daylight and stock returns (Seasonal Affective Disorder). That reduces to a calendar rule on daily prices, tested here on US equities because Romanian stocks are not available.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use the calendar date of the decision day (month, day). Autumn window is Sep 23 to Dec 20 inclusive; winter window is Dec 21 to Mar 20 inclusive. Weights are +1, -1 or 0. Return the target weight every day.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review sad-daylight-season-murgea-2016 --match yes` (or `--match no --note "..."`)
