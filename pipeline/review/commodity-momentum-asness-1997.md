# Commodity Futures Cross-Sectional Momentum (`commodity-momentum-asness-1997`)

- Outcome: **published** on 2026-12-25 (AI-generated, unverified)
- Paper: Parallels Between the Cross-Sectional Predictability of Stock and Country Returns (Clifford S. Asness, John M. Liew, Ross L. Stevens, 1997). https://doi.org/10.3905/jpm.1997.409606
- Found by: openalex (`doi:10.3905/jpm.1997.409606#commodity-futures-cross-sectional-momentum`); text used: abstract only (no open full text)
- One of several strategies in this paper: Commodity futures cross-sectional momentum: The same past-year momentum sort (skipping the latest month) applied to commodity futures (CL=F, BZ=F, NG=F, RB=F, HO=F, GC=F, SI=F, HG=F, PL=F, PA=F, ZC=F, ZS=F, ZW=F, KE=F, ZM=F, ZL=F, LE=F, HE=F, GF=F, KT=F, YO=F, CJ=F, TT=F): monthly, long the top third and short the bottom third.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The past-year momentum sort can be computed directly from daily futures settlement prices. Commodities are a different asset class from the paper's country equity sort, so this is not a near-copy of the main entry, although the application goes beyond what the paper tests.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Build month-end prices by grouping the history by calendar month and taking the last non-NaN close per market; the last row is month t, so the signal is m.iloc[-2] / m.iloc[-13] - 1. At least 13 monthly rows are needed, otherwise return all zeros. Do not forward-fill a missing month into the t-12 or t-1 value. Make sure floating-point error cannot push the sum of absolute weights above 2 (for example, scale each leg by 0.99999). Return explicit zero weights for unselected markets.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review commodity-momentum-asness-1997 --match yes` (or `--match no --note "..."`)
