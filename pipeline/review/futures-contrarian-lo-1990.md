# Cross-Asset Futures Weekly Contrarian (`futures-contrarian-lo-1990`)

- Outcome: **published** on 2026-12-25 (AI-generated, unverified)
- Paper: When are Contrarian Profits Due to Stock Market Overreaction? (Andrew W. Lo, A. Craig MacKinlay, 1990). https://doi.org/10.3386/w2977
- Found by: openalex (`doi:10.3386/w2977#cross-asset-futures-weekly-contrarian`); text used: abstract only (open-access PDF: HTTP 403 for https://doi.org/10.3386/w2977)
- One of several strategies in this paper: Cross-asset futures weekly contrarian: Apply the same weekly losers-minus-winners weighting across futures in several asset classes (ES=F, NQ=F, ZN=F, ZB=F, CL=F, NG=F, GC=F, HG=F, ZC=F, ZS=F, ZW=F, LE=F, 6E=F, 6J=F, 6B=F, 6A=F), scaling each return and position by the market's recent volatility. Rebalanced weekly.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The weekly losers-minus-winners weighting can be computed from daily futures prices alone. Applied across equity-index, bond, energy, metal, agricultural and currency futures, it trades a different market from a stock-level contrarian strategy.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Find weekly closes by grouping the price history by calendar week (periods ending Friday) and taking the last row of each. The previous week's close is the last row of the week before the decision date's week. Compute daily returns per market on its non-missing prices; if a market has no price on the decision date or at the previous week's end, treat it as ineligible. Treat non-positive or non-finite prices as missing. Guard against floating-point rounding pushing gross exposure above 2 (for example, scale to 2 - 1e-9).

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review futures-contrarian-lo-1990 --match yes` (or `--match no --note "..."`)
