# Commodity Futures Momentum (Macromomentum Rule, 6-Month Overlapping) (`commodity-macromom-bhojraj-2006`)

- Outcome: **published** on 2026-12-25 (AI-generated, unverified)
- Paper: Macromomentum: Returns Predictability in International Equity Indices* (Sanjeev Bhojraj, Bhaskaran Swaminathan, 2006). https://doi.org/10.1086/497416
- Found by: openalex (`doi:10.1086/497416#commodity-futures-macromomentum`); text used: abstract only (no open full text)
- One of several strategies in this paper: Commodity futures macromomentum: The same cross-sectional rule on commodity futures (CL=F, BZ=F, NG=F, RB=F, HO=F, GC=F, SI=F, HG=F, PL=F, ZC=F, ZS=F, ZW=F, ZM=F, ZL=F, LE=F, HE=F, KT=F, YO=F, CJ=F, TT=F): monthly, long the top quarter and short the bottom quarter by 6-month return, with 6-month overlapping holding.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper's cross-sectional momentum rule can be applied to 20 commodity futures using daily settlement prices alone. It is a different asset class from the main country-index entry, so it adds distinct returns.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Build month-end prices by grouping the daily closes by calendar month and taking the last non-missing value per market within each month (do not forward-fill from earlier months). The current decision date is the latest month-end. The six cohorts use month-ends t, t-1, ..., t-5, each needing the price six months before it, so 12 monthly observations are used in total. Break ties in the ranking by ticker name in alphabetical order so results are deterministic. Winners and losers cannot overlap because n is at most a quarter of the eligible count. Use price ratios only, never price levels.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review commodity-macromom-bhojraj-2006 --match yes` (or `--match no --note "..."`)
