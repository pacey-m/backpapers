# Recency-Weighted Regression Timing Across Futures Markets (`wls-futures-timing-hsieh-2012`)

- Outcome: **published** on 2026-12-25 (AI-generated, unverified)
- Paper: Application Of Tactical Style Allocation For Global Equity Portfolios (Heng-Hsing Hsieh, Kathleen Hodnett, Paul Van Rensburg, 2012). https://doi.org/10.19030/iber.v11i7.7061
- Found by: openalex (`doi:10.19030/iber.v11i7.7061#wls-forecast-timing-across-futures-markets`); text used: abstract only (open-access PDF: HTTP 301 for https://clutejournals.com/index.php/IBER/article/download/7061/7135)
- One of several strategies in this paper: WLS forecast timing across futures markets: Apply the same recency-weighted regression of next month's return on the trailing three-month return to ES=F, ZN=F, GC=F, CL=F, HG=F, ZC=F, 6E=F and 6J=F, going long when the forecast is positive and short when it is negative, with inverse-volatility sizing and monthly rebalancing.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper's recency-weighted regression forecast needs only past prices and can be applied long/short to futures across asset classes. It trades different markets from the main value/momentum style-rotation entry, so it is not a near-copy.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Build month-end closes by taking the last available close in each calendar month of the history passed in; the decision date is the last session of its month. Require the 28 month-end values to be non-NaN for a market to be eligible. About 590 sessions are needed, within the 700-session window. If the weighted variance of x is zero, give the market zero weight. If any month-end price used as a denominator is zero or negative (possible in principle with back-adjusted crude oil), treat the market as ineligible for that decision. Compute daily returns on the non-NaN closes of each market. Return an explicit weight, possibly 0, for every market on every decision date.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review wls-futures-timing-hsieh-2012 --match yes` (or `--match no --note "..."`)
