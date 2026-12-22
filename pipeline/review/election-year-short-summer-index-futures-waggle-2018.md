# Election-Year Summer Short on US Index Futures (`election-year-short-summer-index-futures-waggle-2018`)

- Outcome: **published** on 2026-12-22 (AI-generated, unverified)
- Paper: Is the “sell in May and go away” adage the result of an election-year effect? (Doug Waggle, Pankaj Agrrawal, 2018). https://doi.org/10.1108/mf-12-2017-0505
- Found by: openalex (`doi:10.1108/mf-12-2017-0505#election-year-sell-in-may-on-index-futures`); text used: abstract only (no open full text)
- One of several strategies in this paper: Election-year sell-in-May on index futures: Monthly, long ES=F, NQ=F and RTY=F equally weighted, flipping to short for May-October of even years, long otherwise.
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract's election-year sell-in-May finding can be traded directly as a calendar rule on equity index futures, short in May-October of even (congressional election) years and long otherwise. The details are assumed and listed in the deviations.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Month-end decision: look at the month of the next calendar month (December decision -> January of the next year, which is long). Weights are the same for all three futures. Check futures-return handling per the engine; no price-level logic is needed.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review election-year-short-summer-index-futures-waggle-2018 --match yes` (or `--match no --note "..."`)
