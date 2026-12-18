# Combination Moving Average Timing on Multi-Asset Futures (`cma-futures-multi-asset-glabadanidis-2016`)

- Outcome: **published** on 2026-12-18 (AI-generated, unverified)
- Paper: Timing the Market with a Combination of Moving Averages (Paskalis Glabadanidis, 2016). https://doi.org/10.1111/irfi.12107
- Found by: openalex (`doi:10.1111/irfi.12107#cma-on-equity-index-and-treasury-futures`); text used: abstract only (no open full text)
- One of several strategies in this paper: CMA on equity index and Treasury futures: Apply the same six-window moving-average combination to ES=F, NQ=F, RTY=F, ZN=F, ZB=F, GC=F and CL=F. Weight each market at f/7 of notional exposure, with daily rebalancing.
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract describes a combination of simple moving-average timing rules. Applied to liquid futures across equity indices, Treasuries, gold and crude oil, this is a distinct long-or-flat trend rule on a different asset class from the stock-based main entry.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Need at least 200 sessions of history per market before trading it; before that use weight 0. Weights are recomputed daily and trades happen at the next close. Use the back-adjusted close series as given. Skip a market with missing data (weight 0).

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review cma-futures-multi-asset-glabadanidis-2016 --match yes` (or `--match no --note "..."`)
