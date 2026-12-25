# Low Idiosyncratic Volatility in Commodity Futures (`ivol-commodity-futures-ang-2006`)

- Outcome: **published** on 2026-12-25 (AI-generated, unverified)
- Paper: The Cross-Section of Volatility and Expected Returns (Andrew Ang, Robert J. Hodrick, Yuhang Xing, Xiaoyan Zhang, 2006). https://doi.org/10.3386/w10852
- Found by: openalex (`doi:10.3386/w10852#idiosyncratic-volatility-in-futures`); text used: abstract only (open-access PDF: HTTP 403 for https://doi.org/10.3386/w10852)
- One of several strategies in this paper: Idiosyncratic volatility in futures: Monthly, across commodity futures (CL=F, NG=F, RB=F, HO=F, GC=F, SI=F, HG=F, PL=F, ZC=F, ZS=F, ZW=F, ZM=F, ZL=F, LE=F, HE=F, KT=F, YO=F, CJ=F, TT=F), measure each market's residual volatility from a regression of the past month's daily returns on the equal-weighted commodity average. Go long the lowest third and short the highest third.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper's low idiosyncratic volatility signal can be computed from daily futures returns, and applying it across commodity futures is distinct from a stock-based main entry. Only the abstract is available, so the details are documented assumptions.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use pct_change without forward-filling (fill_method=None). Take the window as the returns whose dates fall in the same year and month as the decision date, computing returns on the full price history first so the first day of the month has a return. A market with a missing price on a day has no return for that day and the next. Use np.linalg.lstsq or the closed-form slope, and ddof=1 for the residual standard deviation (it does not affect ranking much). Break ties by ticker order. Return 0 weight for every market not selected.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review ivol-commodity-futures-ang-2006 --match yes` (or `--match no --note "..."`)
