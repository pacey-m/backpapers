# Price-Based Value Timing Across Futures Markets (`price-value-futures-lee-2017`)

- Outcome: **published** on 2026-12-26 (AI-generated, unverified)
- Paper: Practical Applications of Factors Timing Factors (Wai Lee, 2017). https://doi.org/10.3905/pa.5.3.245
- Found by: openalex (`doi:10.3905/pa.5.3.245#price-based-value-timing-across-futures`); text used: abstract only (no open full text)
- One of several strategies in this paper: Price-based value timing across futures: Monthly, go long each future whose back-adjusted log price is below its 630-session average and short each one above it, in equal notional weights, on ES=F, ZN=F, CL=F, NG=F, GC=F, HG=F, ZC=F, ZS=F, 6E=F and 6J=F. This applies the same valuation-timing signal to other asset classes.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The valuation-timing idea can be tested with a price-only value measure on ten liquid futures. It trades different markets from the main entry, and the choice of valuation measure and all parameters is our own assumption.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Treat each column separately: drop NaN and non-positive values, then take the last 630 observations. Do not forward-fill before counting. Return weights for all ten tickers on every month-end, with 0 for those without enough history, so the first decision needs no special handling. The function's history window (about 700 sessions) is enough for 630 observations. The signal depends only on price ratios, so the level of the back-adjustment does not matter.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review price-value-futures-lee-2017 --match yes` (or `--match no --note "..."`)
