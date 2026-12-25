# Volatility-Surprise Timing Across Diversified Futures (`unexpvol-futures-zakamulin-2014`)

- Outcome: **published** on 2026-12-25 (AI-generated, unverified)
- Paper: Dynamic Asset Allocation Strategies Basedon Unexpected Volatility (Valeriy Zakamulin, 2014). https://doi.org/10.3905/jai.2014.16.4.037
- Found by: openalex (`doi:10.3905/jai.2014.16.4.037#unexpected-volatility-timing-across-futures`); text used: abstract only (no open full text)
- One of several strategies in this paper: Unexpected volatility timing across futures: Apply the same monthly volatility-surprise signal separately to each market in a diversified futures set (ZN=F, GC=F, SI=F, HG=F, CL=F, NG=F, ZC=F, ZS=F, ZW=F, 6E=F, 6J=F, 6A=F). Each market gets an equal slice, held long when its own volatility surprise is zero or negative and short when it is positive, rebalanced monthly.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The volatility-surprise signal needs only daily closes, so it can be applied to each of the listed futures markets. It trades bonds, metals, energy, grains and currencies long or short, which sets it apart from a stock-market timing entry.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Group daily returns by calendar month using the dates in the window. Compute returns on each market's own non-missing closes. Drop the first month in the history window if it is partial (the 15-return minimum does not catch every partial month, so drop it explicitly). A regression pair (vol(m-1), vol(m)) is valid only if both months are adjacent calendar months and both are non-missing. The pair ending at month t is excluded from the fit. If the regressor has zero variance, set the weight to 0. Non-finite returns (for example from a non-positive price) should be dropped. Return a weight for all twelve tickers at every rebalance.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review unexpvol-futures-zakamulin-2014 --match yes` (or `--match no --note "..."`)
