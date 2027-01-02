# Bitcoin 10/20-Day EMA Crossover (`btc-ema-cross-buberkoku-2022`)

- Outcome: **published** on 2027-01-02 (AI-generated, unverified)
- Paper: Examining The Performance Of Technical Analysis Trading Strategies Applied To Cryptocurrency Markets (Önder Büberkökü, 2022). https://dergipark.org.tr/tr/pub/fbujoss/issue/74823/1163488
- Found by: openalex (`title:examining the performance of technical analysis trading strategies applied to cryptocurrency markets`); text used: full text (https://dergipark.org.tr/tr/download/article-file/2602301), read in memory
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper states daily long-or-cash moving-average rules on Bitcoin and Ethereum and reports their returns and Sharpe ratios, all computable from daily crypto closes. Its conclusion names the 10/20-day exponential moving-average crossover as the best Bitcoin strategy, so that rule is the main entry.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: 1.66, annual return: 1.4677, annual vol: 0.563
- Where: Table 1, p. 266, row EMA(10) ≥ EMA(20) for Bitcoin, March 2020 to June 2022; the table note says return and standard deviation are annualised. No trading costs are mentioned.

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 3.2, p. 263); our own choice: Smoothing factor 2/(N+1), recursive calculation over all history and including the current close.
- Rule 2: found in the paper (Section 5 (conclusion), p. 269); our own choice: Position size of 100% of NAV.
- Rule 3: found in the paper (Section 3.2, example strategies and Equation (2), pp. 263-264)
- Rule 4: found in the paper (Section 3.2, p. 264)

## What a second reading of the paper found
Sent back for correction before the code was written.

- The rules trade price against SMA(10), one of the weaker Bitcoin rules (Sharpe 0.90). The conclusion and Table 1 name EMA(10) ≥ EMA(20) as Bitcoin's best (Sharpe 1.66). Use that: hold BTC when the 10-day EMA is at or above the 20-day EMA, else cash. The deviation claiming no main rule is named should go. (the paper: "Bitcoin için en iyi yatırım stratejisinin EMA (10) ≥ EMA (20)")

## Notes from extraction to coding
Compute both averages with pandas ewm(span=N, adjust=False).mean() on all non-missing closes up to and including the decision day. The comparison is EMA10 >= EMA20 (a tie means long). If fewer than 20 closes are available, return weight 0. Return a target weight (1.0 or 0.0) on every daily decision date.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review btc-ema-cross-buberkoku-2022 --match yes` (or `--match no --note "..."`)
