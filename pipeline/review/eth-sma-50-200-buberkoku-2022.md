# Ethereum 50/200-Day Moving Average Crossover (`eth-sma-50-200-buberkoku-2022`)

- Outcome: **published** on 2027-01-02 (AI-generated, unverified)
- Paper: Examining The Performance Of Technical Analysis Trading Strategies Applied To Cryptocurrency Markets (Önder Büberkökü, 2022). https://dergipark.org.tr/tr/pub/fbujoss/issue/74823/1163488
- Found by: openalex (`title:examining the performance of technical analysis trading strategies applied to cryptocurrency markets#ethereum-50-200-day-moving-average-crossover`); text used: full text (https://dergipark.org.tr/tr/download/article-file/2602301), read in memory
- One of several strategies in this paper: Ethereum 50/200-day moving average crossover: Hold ETH-USD while its 50-day simple moving average is at or above its 200-day simple moving average, otherwise cash; checked daily. It is a much slower trend signal on a different coin than the main entry.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The authors state the 50/200-day simple moving average rule and report its result for Ethereum (Table 2), and it needs only daily ETH-USD closes. It differs from the Bitcoin 10/20-day EMA entry in coin and in trading horizon.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: 1.4, annual return: 2.4692, annual vol: 0.9349
- Where: Table 2, p. 268, row SMA(50) ≥ SMA(200), Ethereum, March 2020 to June 2022, annualised return and standard deviation. The paper describes no trading costs, and does not state the risk-free rate used in the Sharpe ratio.

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 3.2, p. 264)
- Rule 2: found in the paper (Section 3.2, p. 263)
- Rule 3: found in the paper (Table 2, p. 268 (Ethereum); the crossover condition is Equation (2), p. 263); our own choice: The 100% weight is our choice.
- Rule 4: found in the paper (Section 3.2, strategy examples 4 and 5, pp. 263-264); our own choice: The estimate of the share of days out of the market is ours.

## Notes from extraction to coding
Universe is ETH-USD only. Use the last 200 non-missing daily closes up to the decision date; with fewer than 200, return zero weight. Compare SMA50 >= SMA200 (equality means long). The target is 1.0 or 0.0 each day, with no stops, filters or scaling. Warm up on all available history from 2017-11-09 so the first position can be taken as soon as the 200th close exists.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review eth-sma-50-200-buberkoku-2022 --match yes` (or `--match no --note "..."`)
