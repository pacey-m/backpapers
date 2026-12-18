# Moving-Average Momentum Ranking in Commodity Futures (Long Best, Short Worst) (`ma-rank-commodity-futures-narayan-2014`)

- Outcome: **published** on 2026-12-18 (AI-generated, unverified)
- Paper: Do Momentum‐Based Trading Strategies Work in the Commodity Futures Markets? (Paresh Kumar Narayan, Huson Joher Ali Ahmed, Seema Narayan, 2015). https://doi.org/10.1002/fut.21685
- Found by: openalex (`doi:10.1002/fut.21685`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract describes ranking commodities by moving-average trading rule performance, going long the best and short the worst; this can be implemented with CME commodity futures daily prices, with assumptions filled in.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use ES-style back-adjusted prices; compute MAs on adjusted closes (ratios only matter via crossovers, which are fine on back-adjusted levels but if prices can be nonpositive, use sign of difference anyway). Skip commodities lacking history. Weights sum: +0.75 long, -0.25 short.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review ma-rank-commodity-futures-narayan-2014 --match yes` (or `--match no --note "..."`)
