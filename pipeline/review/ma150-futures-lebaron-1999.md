# 150-Day Moving Average Long/Short on Non-Currency Futures (`ma150-futures-lebaron-1999`)

- Outcome: **published** on 2026-12-25 (AI-generated, unverified)
- Paper: Technical trading rule profitability and foreign exchange intervention (Blake D. LeBaron, 1999). https://doi.org/10.1016/s0022-1996(98)00061-0
- Found by: openalex (`doi:10.1016/s0022-1996(98)00061-0#150-day-moving-average-rule-on-non-currency-futures`); text used: abstract only (no open full text)
- One of several strategies in this paper: 150-day moving-average rule on non-currency futures: Each day, go long each future whose back-adjusted price is above its 150-session moving average and short if below, in equal slices with 100% gross exposure. Markets: ES=F, NQ=F, ZN=F, ZB=F, CL=F, NG=F, GC=F, HG=F, ZC=F, ZS=F, ZW=F and LE=F, rebalanced daily.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The 150-day moving-average rule needs only daily futures settlement prices. Applied to equity-index, Treasury, energy, metal, grain and livestock futures, it gives returns distinct from the currency entry.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
For each column, drop NaNs, require at least 150 observations, and take the mean of the last 150 values including the current one. If a market has no price on the decision date (for example a holiday gap), use its latest available price for the signal. Compare price levels only within the same back-adjusted series. Return all twelve target weights on every call, never 'no change'. The first decision needs no special handling beyond the 150-observation requirement.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review ma150-futures-lebaron-1999 --match yes` (or `--match no --note "..."`)
