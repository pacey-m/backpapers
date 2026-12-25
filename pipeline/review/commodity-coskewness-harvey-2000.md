# Coskewness Premium in Commodity Futures (`commodity-coskewness-harvey-2000`)

- Outcome: **published** on 2026-12-25 (AI-generated, unverified)
- Paper: Conditional Skewness in Asset Pricing Tests (Campbell R. Harvey, Akhtar R. Siddique, 2000). https://doi.org/10.1111/0022-1082.00247
- Found by: openalex (`doi:10.1111/0022-1082.00247#coskewness-in-commodity-futures`); text used: abstract only (no open full text)
- One of several strategies in this paper: Coskewness in commodity futures: Monthly, rank commodity futures (CL=F, BZ=F, NG=F, RB=F, HO=F, GC=F, SI=F, HG=F, PL=F, PA=F, ZC=F, ZS=F, ZW=F, KE=F, ZM=F, ZL=F, LE=F, HE=F, GF=F, KT=F, YO=F, CJ=F, TT=F) by their coskewness with the equity market (ES=F as signal, weight 0), using about 30 months of monthly returns. Go long the most negative third and short the most positive third.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. Coskewness with the equity market needs only daily futures prices, so it can be tested directly as a monthly long-short sort on commodity futures. It applies the paper's signal to a different asset class from the stock-based main entry.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Month-end prices are the last available close in each calendar month within the history passed in; the decision date is the latest month-end. Do not forward-fill a missing month: a commodity without a price in any of the 31 months is ineligible. Skip a commodity whose residual variance is zero. Break ranking ties by the order of the instrument list, so the result is deterministic. Prices are back-adjusted, so use only price ratios. Return an explicit 0 weight for ES=F.

## Validation
- Code attempts: 2 (passed on the first try: no)
- Attempt 1 failed: forbidden_calls: line 106: attribute '.__getitem__' is not allowed (no dunder attributes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review commodity-coskewness-harvey-2000 --match yes` (or `--match no --note "..."`)
