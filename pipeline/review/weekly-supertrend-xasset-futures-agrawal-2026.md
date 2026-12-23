# Weekly Supertrend Trend Filter on Cross-Asset Futures (`weekly-supertrend-xasset-futures-agrawal-2026`)

- Outcome: **published** on 2026-12-23 (AI-generated, unverified)
- Paper: Can a Weekly Trend Strategy Beat Buy and Hold on Indian Equity Indices? Evidence from Data Between January 2017 and July 2026 (Ayush Agrawal, 2026). https://doi.org/10.5281/zenodo.23911438
- Found by: openalex (`doi:10.5281/zenodo.23911438#weekly-supertrend-trend-on-cross-asset-futures`); text used: open-access PDF (https://zenodo.org/records/23911439/files/Agrawal_2026_Weekly_Trend_Strategy_vs_Buy_and_Hold.pdf), read in memory
- One of several strategies in this paper: Weekly Supertrend trend on cross-asset futures: Apply a weekly close-only Supertrend (35 weeks, multiple 3) to each of ZN=F, GC=F, CL=F, 6E=F and ES=F; go long equal-risk weights when a market's close is above its line and flat (or short) when below, rebalanced weekly.
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The paper's weekly Supertrend rule can be computed from daily closes, and this entry applies it to long-only cross-asset futures (a different asset class from the paper's Indian equity indices), so it is not a near-copy of the main entry. The paper gives full parameters; the ATR has to be built from closes only, which is documented as a deviation.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use weekly closes taken as the last available session close of each week. Work on log prices (back-adjusted futures can be level-distorted). If fewer than 36 weekly closes are available, hold no position. A market with missing prices or zero volatility gets weight 0. The Supertrend recursion is path-dependent; always rerun it from the first weekly bar in the available window. On the first valid week, set the initial final_upper/final_lower to the basic bands.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review weekly-supertrend-xasset-futures-agrawal-2026 --match yes` (or `--match no --note "..."`)
