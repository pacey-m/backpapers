# Cross-Asset Futures Carry Within Sectors (`futures-carry-berge-2011`)

- Outcome: **published** on 2026-12-26 (AI-generated, unverified)
- Paper: Currency Carry Trades (Travis J. Berge, Òscar Jordà, Alan M. Taylor, 2011). https://doi.org/10.1086/658309
- Found by: openalex (`doi:10.1086/658309#cross-asset-futures-carry`); text used: abstract only (open-access PDF: HTTP 403 for https://doi.org/10.3386/w16491)
- One of several strategies in this paper: Cross-asset futures carry: At each month-end, rank equity-index, Treasury, energy, metal, grain and livestock futures by annualised roll yield within each group, going long the higher-carry and short the lower-carry markets (ES=F, NQ=F, RTY=F, ZT=F, ZN=F, ZB=F, CL=F, NG=F, GC=F, HG=F, ZC=F, ZS=F, ZW=F, LE=F, HE=F). This applies the carry signal outside currencies.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. A carry sort across equity-index, Treasury and commodity futures can be computed from the engine's daily settlements and roll yields. It trades different instruments from the paper's currency carry, although it is our extension of the signal and not the paper's own test.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use daily simple returns of each back-adjusted front series; do not use price levels. Drop missing values per market before taking the last 60 returns. RTY=F history may start in mid-2017, so until it is eligible the equity group trades ES=F against NQ=F; do not require all 15 markets to be present. Always return a full set of target weights (zeros for unselected markets) on each month-end, including the first decision.

## Validation
- Code attempts: 2 (passed on the first try: no)
- Attempt 1 failed: forbidden_calls: line 96: attribute '.__getitem__' is not allowed (no dunder attributes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review futures-carry-berge-2011 --match yes` (or `--match no --note "..."`)
