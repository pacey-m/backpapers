# High-Uncertainty Momentum in Commodity Futures (`hivol-commodity-momentum-zhang-2006`)

- Outcome: **published** on 2026-12-25 (AI-generated, unverified)
- Paper: Information Uncertainty and Stock Returns (Frank Zhang, 2006). https://doi.org/10.1111/j.1540-6261.2006.00831.x
- Found by: openalex (`doi:10.2139/ssrn.535783#high-uncertainty-momentum-in-commodity-futures`); text used: abstract only (no open full text)
- One of several strategies in this paper: High-uncertainty momentum in commodity futures: Monthly, among the more volatile half of commodity futures (CL=F, BZ=F, NG=F, RB=F, HO=F, GC=F, SI=F, HG=F, PL=F, PA=F, ZC=F, ZS=F, ZW=F, KE=F, ZM=F, ZL=F, LE=F, HE=F, GF=F, KT=F, YO=F, CJ=F, TT=F), ranked by 52-week weekly return volatility, go long the top third and short the bottom third by 11-month return skipping the latest month.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The requested variant needs only daily commodity futures returns, which the engine provides. It applies the paper's high-uncertainty momentum idea to a different asset class from the stock-based main entry.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Month-end close = last available daily close in that calendar month; compute month-ends and weekly closes per market with forward fill of at most 5 sessions. Group weeks by ISO year and week (or W-FRI periods) and drop nothing for the partial current week. Weekly returns are pct_change of the last 53 weekly closes, std with ddof=1. Break ties in volatility or momentum by the order of the instruments list. Make sure the sum of absolute weights does not exceed 2 through floating-point rounding (for example, scale by 0.999999). The returned weights must include zero for unselected markets, so old positions are closed.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review hivol-commodity-momentum-zhang-2006 --match yes` (or `--match no --note "..."`)
