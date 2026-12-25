# Low Price Level Timing across Futures (`low-price-level-futures-keim-1986`)

- Outcome: **published** on 2026-12-25 (AI-generated, unverified)
- Paper: Predicting returns in the stock and bond markets (Donald B. Keim, Robert F. Stambaugh, 1986). https://doi.org/10.1016/0304-405x(86)90070-x
- Found by: openalex (`doi:10.1016/0304-405x(86)90070-x#low-price-level-timing-across-futures`); text used: abstract only (no open full text)
- One of several strategies in this paper: Low price level timing across futures: Monthly, for each of a diversified set of futures (CL=F, NG=F, GC=F, HG=F, ZC=F, ZS=F, ZW=F, LE=F, 6E=F, 6J=F, 6A=F, ZN=F), go long when the back-adjusted price is below its 2-year average and short when above, with equal weights. This applies the paper's idea that low price levels predict higher returns to other asset classes.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper's idea that low asset price levels predict higher returns can be tested directly with daily futures prices by comparing each market with its 2-year average. It uses different instruments and long-short positions across many asset classes, so it is not a near-copy of the stock and bond timing entry.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
For each column, drop NaN values, take the last 504 observations and compare the last one with their mean. Use a plain ratio or difference comparison, with no logarithms, so unusual price values cannot cause errors. If a market has fewer than 504 observations, set its weight to 0. Every rebalance returns the full set of target weights.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review low-price-level-futures-keim-1986 --match yes` (or `--match no --note "..."`)
