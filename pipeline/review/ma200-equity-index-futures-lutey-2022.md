# 200-Day Moving Average Timing on US Equity Index Futures (`ma200-equity-index-futures-lutey-2022`)

- Outcome: **published** on 2026-12-23 (AI-generated, unverified)
- Paper: Robust Testing for Bollinger Band, Moving Average and Relative Strength Index (Matt Lutey, 2022). https://doi.org/10.58886/jfi.v20i1.3218
- Found by: openalex (`doi:10.58886/jfi.v20i1.3218#ma-200-day-timing-on-equity-index-futures`); text used: abstract only (open-access PDF: GET https://jfi.aof-mbaa.org/index.php/jfi/article/download/3218/3088 failed: <urlopen error [Errno -2] Name or service not known>)
- One of several strategies in this paper: MA 200-day timing on equity index futures: Daily rebalance on ES=F, NQ=F, RTY=F and YM=F, each long when its close is above its 200-day moving average and flat otherwise, with weight 0.25 per market.
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The paper's moving-average timing rule needs only daily closes. This entry applies it to the four CME equity index futures, a different market from the CRSP volatility-decile portfolios of the main entry, so it is not a near-copy.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Weights are 0.25 per market when close > SMA200, else 0. Compare the close with the SMA of the same back-adjusted series. Return no signal (all zeros) until 200 closes exist.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review ma200-equity-index-futures-lutey-2022 --match yes` (or `--match no --note "..."`)
