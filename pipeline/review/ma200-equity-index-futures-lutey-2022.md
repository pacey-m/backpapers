# 10-Day Moving-Average Timing of Equity Index Futures (`ma200-equity-index-futures-lutey-2022`)

- Outcome: **published** on 2026-12-31 (AI-generated, unverified)
- Paper: Robust Testing for Bollinger Band, Moving Average and Relative Strength Index (Matt Lutey, 2022). https://doi.org/10.58886/jfi.v20i1.3218
- Found by: openalex (`doi:10.58886/jfi.v20i1.3218#ma-200-day-timing-on-equity-index-futures`); text used: full text (https://jfi-aof.org/index.php/jfi/article/download/3218/3088), read in memory, references and proofs removed (1,959 characters)
- One of several strategies in this paper: MA 200-day timing on equity index futures: Daily rebalance on ES=F, NQ=F, RTY=F and YM=F, each long when its close is above its 200-day moving average and flat otherwise, with weight 0.25 per market.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper has no 200-day average: its moving-average timing rule is the 10-day one (long when the close is above its 10-day average, otherwise out). That rule can be applied unchanged to equity index futures with daily settlement prices.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: our own choice: The four equity index futures and the 25% slice per market.
- Rule 2: found in the paper (Section III, Results, p. 31)
- Rule 3: found in the paper (Table 1(c) caption, p. 37); our own choice: Treating equality as out of the market; the 40% time-out estimate.
- Rule 4: found in the paper (Table 1(c) caption, p. 37)

## Notes from extraction to coding
Use the back-adjusted front-contract closes; compare the latest close with the mean of the last 10 non-missing closes, including the latest. The rule is a level condition, so no crossing state is needed and the first decision follows directly from the comparison. A market with fewer than 10 closes gets weight 0, and its slice is not redistributed to the others. Return the full target weights for all four markets on every session.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review ma200-equity-index-futures-lutey-2022 --match yes` (or `--match no --note "..."`)
