# Bond Timing with the Term Spread and Depressed Small-Cap Prices (`bond-timing-spread-smallcap-level-keim-1986`)

- Outcome: **published** on 2026-12-25 (AI-generated, unverified)
- Paper: Predicting returns in the stock and bond markets (Donald B. Keim, Robert F. Stambaugh, 1986). https://doi.org/10.1016/0304-405x(86)90070-x
- Found by: openalex (`doi:10.1016/0304-405x(86)90070-x#bond-timing-with-price-level-and-yield-spread`); text used: abstract only (no open full text)
- One of several strategies in this paper: Bond timing with price level and yield spread: Monthly, hold long Treasuries (TLT) and high-yield bonds (HYG) in larger size when the 10-year minus 3-month yield spread (^TNX, ^IRX) is above its 2-year average and when the small-cap index (^RUT) is below its 2-year average, otherwise stay in cash.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The idea that price levels and yield spreads predict bond returns can be tested monthly with TLT and HYG, using Treasury yield indices and the Russell 2000 as signals. It trades bonds on two predictive signals, so it is a distinct test from a stock-market timing rule.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Compute the 504-session averages on the daily series after forward-filling, and require 504 non-missing observations for each signal. If they are not available, return zero weights. The universe includes the three signal tickers, which must always be given weight 0. ^IRX can be near zero or slightly negative; use the simple difference, with no ratios or logs.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review bond-timing-spread-smallcap-level-keim-1986 --match yes` (or `--match no --note "..."`)
