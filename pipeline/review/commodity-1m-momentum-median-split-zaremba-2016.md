# Commodity 1-Month Momentum, Median Long-Short (`commodity-1m-momentum-median-split-zaremba-2016`)

- Outcome: **published** on 2026-12-19 (AI-generated, unverified)
- Paper: Strategies Based on Momentum and Term Structure in Financialized Commodity Markets (Adam Zaremba, 2016). https://doi.org/10.20409/berj.2016116803
- Found by: openalex (`doi:10.20409/berj.2016116803#commodity-1-month-momentum-long-short`); text used: open-access PDF (https://www.berjournal.com/?file_id=316), read in memory
- One of several strategies in this paper: Commodity 1-month momentum long-short: Monthly: rank the same commodity futures by prior 1-month return (the paper also tests 3 and 12 months). Long the top half and short the bottom half, equal weighted with gross exposure 1.
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The 1-month commodity momentum long-short sort can be built from back-adjusted CME futures prices, using the paper's median split and equal weights, with only price data needed.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: 0.8, annual return: None, annual vol: None
- Where: Table 4, 1-month momentum, 'All' column: average monthly excess return 0.39%, std 5.09%. The printed Sharpe of 0.80 looks copied from Table 2 and is inconsistent with these figures (0.39/5.09 monthly is about 0.27 annualised), so treat it as unreliable.

## Notes from extraction to coding
Month-end close = last NYSE session of each month. Drop NaN markets at each date. Weights for odd N: median market is 0. The engine's own roll handling needs no special treatment.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review commodity-1m-momentum-median-split-zaremba-2016 --match yes` (or `--match no --note "..."`)
