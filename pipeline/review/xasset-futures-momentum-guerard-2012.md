# Cross-Asset Futures Momentum (12-1 Month, Long-Short Thirds) (`xasset-futures-momentum-guerard-2012`)

- Outcome: **published** on 2026-12-25 (AI-generated, unverified)
- Paper: Investing with Momentum: The Past, Present, and Future (John B. Guerard, Ganlin Xu, Mustafa N. Gultekin, 2012). https://doi.org/10.3905/joi.2012.21.1.068
- Found by: openalex (`doi:10.3905/joi.2012.21.1.068#cross-asset-futures-momentum`); text used: abstract only (no open full text)
- One of several strategies in this paper: Cross-asset futures momentum: Each month-end, rank futures by their return from month-end t-12 to t-1, buy the top third and short the bottom third with equal weights. Instruments: ES=F, NQ=F, RTY=F, ZT=F, ZN=F, ZB=F, CL=F, NG=F, GC=F, SI=F, HG=F, ZC=F, ZS=F, ZW=F, LE=F, HE=F, 6E=F, 6J=F, 6B=F, 6A=F, 6C=F.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The momentum ranking the abstract points to needs only past prices, so it can be tested on a cross-asset set of futures. This differs from a stock-selection entry in both instruments and return drivers. The futures application is our own extension of the paper's idea.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Group the daily closes by calendar month and take the last non-missing close in each month. The current decision date closes month t, so with month-end series m the signal is m[-2] / m[-13] - 1, which needs at least 13 monthly rows. Break ties deterministically (stable sort in universe order). Return all 21 tickers with zeros for unselected ones. Make sure floating-point rounding does not push gross exposure above 2, for example by scaling the weights by (1 - 1e-9).

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review xasset-futures-momentum-guerard-2012 --match yes` (or `--match no --note "..."`)
