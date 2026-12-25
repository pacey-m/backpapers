# Moving-Average Momentum Across Commodity Futures (`commodity-ma-momentum-okunev-2003`)

- Outcome: **published** on 2026-12-25 (AI-generated, unverified)
- Paper: Do Momentum-Based Strategies Still Work in Foreign Currency Markets? (John Okunev, Derek R. White, 2003). https://doi.org/10.2307/4126758
- Found by: openalex (`doi:10.2307/4126758#moving-average-momentum-across-commodity-futures`); text used: abstract only (no open full text)
- One of several strategies in this paper: Moving-average momentum across commodity futures: Apply the same rank-by-trend rule (latest month-end over 12-month average) to commodity futures (CL=F, NG=F, GC=F, SI=F, HG=F, ZC=F, ZS=F, ZW=F, LE=F, HE=F, KT=F, YO=F), long the strongest few and short the weakest few, rebalanced monthly.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper's rank-by-moving-average rule needs only daily prices and can be applied to commodity futures. Using a different asset class makes its returns distinct from the currency entry.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Build month-end closes by grouping the daily history by calendar month and taking the last non-missing value in each month; the decision date is the current month's end. Take the last 12 monthly values. A market with no price in the current month is not eligible. Sort by signal descending, breaking ties by the order of the instrument list. Return an explicit weight (including 0) for every instrument on each rebalance. The first decision needs no special handling.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review commodity-ma-momentum-okunev-2003 --match yes` (or `--match no --note "..."`)
