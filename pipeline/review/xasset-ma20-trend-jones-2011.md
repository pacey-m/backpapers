# Short-Term 20-Day Trend on Bond, Commodity and Currency Futures (`xasset-ma20-trend-jones-2011`)

- Outcome: **published** on 2026-12-25 (AI-generated, unverified)
- Paper: A Look at the Use of VIX Futures in Investment Portfolios: Buy-and-Hold versus Tactical Allocations (Travis L. Jones, 2011). https://doi.org/10.3905/jot.2011.6.2.022
- Found by: openalex (`doi:10.3905/jot.2011.6.2.022#short-term-trend-on-cross-asset-futures`); text used: abstract only (no open full text)
- One of several strategies in this paper: Short-term trend on cross-asset futures: Apply the same 20-day moving-average long-or-flat rule, checked daily with equal weights, to non-equity futures: ZN=F, ZB=F, CL=F, NG=F, GC=F, HG=F, ZC=F, ZS=F, LE=F, 6E=F, 6J=F and 6A=F.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The assigned rule, a 20-day moving-average long-or-flat filter on twelve non-equity futures, needs only daily futures settlement prices. It trades different markets from the VIX-based main entry, although the paper itself does not test it on these markets.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
For each column, drop missing values up to the decision date and take the last 20 closes; compare the last of these with their mean. If a market has no price on the decision date, use its latest available close. Return the full weight vector (all twelve tickers) every session, including zeros. Prices are back-adjusted, so only the comparison with the moving average is used, never price levels as such.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review xasset-ma20-trend-jones-2011 --match yes` (or `--match no --note "..."`)
