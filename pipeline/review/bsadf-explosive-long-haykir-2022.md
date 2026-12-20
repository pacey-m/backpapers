# Hold Cryptocurrencies While Flagged as Explosive (BSADF) (`bsadf-explosive-long-haykir-2022`)

- Outcome: **published** on 2026-12-19 (AI-generated, unverified)
- Paper: Speculative bubbles and herding in cryptocurrencies (Özkan HAYKIR, İbrahim Yağlı, 2022). https://doi.org/10.1186/s40854-022-00383-0
- Found by: openalex (`doi:10.1186/s40854-022-00383-0`); text used: open-access PDF (https://jfin-swufe.springeropen.com/counter/pdf/10.1186/s40854-022-00383-0), read in memory
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The paper is a bubble-detection study (PSY/GSADF) with no trading rule of its own. Its closing advice is that investors can profit from explosive price movements, so I implemented a long-only rule that holds a coin while its right-tailed ADF statistic flags explosive behaviour. This is a loose proxy.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
A coin with fewer than 40 days of history gets weight 0. ADF t-stat = OLS slope on y_{t-1} divided by its standard error, with an intercept. Skip start points with fewer than 15 observations. Since weights are recomputed daily, the engine's target-weight rebalancing is enough.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review bsadf-explosive-long-haykir-2022 --match yes` (or `--match no --note "..."`)
