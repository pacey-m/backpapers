# Market Timing with Asset Price Levels and Yield Spread (`price-level-timing-keim-1986`)

- Outcome: **published** on 2026-12-25 (AI-generated, unverified)
- Paper: Predicting returns in the stock and bond markets (Donald B. Keim, Robert F. Stambaugh, 1986). https://doi.org/10.1016/0304-405x(86)90070-x
- Found by: openalex (`doi:10.1016/0304-405x(86)90070-x`); text used: abstract only (no open full text)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper shows that price-level and yield-spread variables known in advance predict stock and bond returns. These can be approximated with free index levels and Treasury yields to build a monthly market-timing rule on small-cap stocks.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Compute each signal on its own non-missing series (drop NaNs before taking the last 500 values). For the spread, align ^TNX and ^IRX by date and drop dates where either is missing before subtracting. The yields are in percent and may be near zero or slightly negative, so use differences, never ratios. 'Below' and 'above' are strict inequalities. Always return a full set of target weights each month (IWM possibly 0).

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review price-level-timing-keim-1986 --match yes` (or `--match no --note "..."`)
