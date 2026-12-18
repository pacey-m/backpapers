# Individual-Stock Moving-Average Trend Following (Long/Short) (`stock-trend-ma-szakmary-2015`)

- Outcome: **published** on 2026-12-18 (AI-generated, unverified)
- Paper: Trend‐Following Trading Strategies in U.S. Stocks: A Revisit (Andrew C. Szakmary, Mary Carol Lancaster, 2015). https://doi.org/10.1111/fire.12065
- Found by: openalex (`doi:10.1111/fire.12065`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract describes moving-average and channel-ratio trend rules applied to individual US stocks without cross-sectional ranking; this can be implemented on S&P 500 members with daily closes, with details filled in from standard choices.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Skip stocks with fewer than 200 valid closes or NaNs in the window. Weights sum to zero net when both sides are non-empty.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review stock-trend-ma-szakmary-2015 --match yes` (or `--match no --note "..."`)
