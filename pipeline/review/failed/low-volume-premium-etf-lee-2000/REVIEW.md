# Low-Minus-High Abnormal Trading Volume in Sector and Industry ETFs (`low-volume-premium-etf-lee-2000`)

- Outcome: **failed** on 2026-12-26 (AI-generated, unverified)
- Paper: Price Momentum and Trading Volume (Charles M.C. Lee, Bhaskaran Swaminathan, 2000). https://doi.org/10.1111/0022-1082.00280
- Found by: openalex (`doi:10.1111/0022-1082.00280#low-minus-high-trading-volume`); text used: abstract only (no open full text)
- One of several strategies in this paper: Low-minus-high trading volume: Ignoring momentum, buy the sector and industry ETFs with the lowest abnormal dollar volume over six months and short those with the highest. Rebalance monthly with six-month overlapping holdings, using daily bars with volume.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The low-minus-high volume effect can be tested on liquid sector and industry ETFs using daily bars with volume from the intraday data set. It uses a volume signal only and no past returns, so it is distinct from a momentum-based entry.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use rebalance 'I' with one-bar-per-day bars and the single decision time 'close'.

Detect the rebalance day by comparing the month of the last bar with the month of the bar before it. Formation dates are the last bar of each earlier month present in the history. Never treat the current month as complete.

The history needed is 5 months plus 378 sessions, about 485 sessions, so request at least 500. In early 2018 only some cohorts have 378 sessions of data (data start in 2016). Average over the cohorts that are valid, meaning at least 6 eligible ETFs.

Close times volume must be split-consistent: several funds (for example OIH, XOP and SMH) have had splits or reverse splits. Check whether the engine's bars adjust price and volume together. If only prices are adjusted, the ratio would jump around a split.

Treat missing or zero-volume days as missing. Require at least 95% valid observations in each of the two windows, and require the window to span the full 378 sessions. Break ranking ties by ticker alphabetically.

If the strategy holds no position on a non-rebalance day, for example at the very start of the backtest, it may build the target from the completed month-ends instead of waiting for the next month.

## Validation
- Code attempts: 3 (passed on the first try: no)
- Attempt 1 failed: data_coverage: XLRE: no intraday prices at 2016-01-25 16:00, inside the first decision's lookback; OIH: no intraday prices at 2016-01-07 16:00, inside the first decision's lookback
- Attempt 2 failed: data_coverage: XLRE: no intraday prices at 2016-02-16 16:00, inside the first decision's lookback; OIH: no intraday prices at 2016-01-27 16:00, inside the first decision's lookback

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review low-volume-premium-etf-lee-2000 --match yes` (or `--match no --note "..."`)
