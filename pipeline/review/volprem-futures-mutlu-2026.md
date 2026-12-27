# Cross-Asset Futures Volatility-Premium Timing with EGARCH Forecasts (`volprem-futures-mutlu-2026`)

- Outcome: **published** on 2026-12-27 (AI-generated, unverified)
- Paper: Borsa İstanbul geleneksel, sürdürülebilirlik, katılım ve kurumsal yönetim endekslerinde risk-getiri ilişkisi: EGARCH-M yaklaşımıyla karşılaştırmalı bir analiz (Salih Mutlu, 2026). https://doi.org/10.15295/bmij.v14i5.2886
- Found by: openalex (`doi:10.15295/bmij.v14i5.2886#cross-asset-futures-volatility-premium-timing`); text used: open-access PDF (https://www.bmij.org/index.php/1/article/download/2886/2213), read in memory
- One of several strategies in this paper: Cross-asset futures volatility-premium timing: Apply the same weekly rule (long when the EGARCH volatility forecast is above its two-year median, else flat) to each of ES=F, ZN=F, GC=F, CL=F, HG=F, ZC=F, ZS=F, LE=F, 6E=F and 6J=F separately, with equal notional of 10% of NAV per market.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper's finding that expected return rises with conditional volatility can be turned into a weekly timing rule that needs only daily futures prices. Applied separately to ten futures across equities, bonds, metals, energy, grains, livestock and currencies, it gives a return stream distinct from a single equity-market version.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Vectorise the filter over the 175 parameter combinations: loop over time once and keep a numpy vector of ln(sigma2), one entry per combination. This keeps weekly refits for ten markets fast.

Build the grid in the order alpha, then gamma, then beta, each ascending. np.argmax then breaks ties by taking the first combination.

Store the whole variance path (N+1 rows by 175 columns), or re-run the filter for the chosen combination. The median uses path entries at 1-based positions N-502 to N+1, which is the last 504 rows.

The likelihood uses t = 51..N (1-based) and excludes the forecast at N+1.

Compute s2 with ddof=0. If s2 is zero or not finite, set the weight to 0. Drop non-finite returns, including any simple return of -1 or below, before counting.

If a market has no price on the decision date, use its returns up to its last available price.

The function returns all ten target weights at every weekly call and never returns 'no change'.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review volprem-futures-mutlu-2026 --match yes` (or `--match no --note "..."`)
