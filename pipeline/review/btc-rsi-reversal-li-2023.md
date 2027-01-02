# Bitcoin RSI 70/20 Reversal (Long or Cash) (`btc-rsi-reversal-li-2023`)

- Outcome: **published** on 2027-01-02 (AI-generated, unverified)
- Paper: Profitability and Data-Snooping Tests of Four Technical Trade Strategies for Cryptocurrency Pair BTC/USDT and ETH/USDT in Cryptocurrency Markets During 2022–2023 (Wei Li, Xinwan Wang, Zigan Wang, Mengxin Yang, 2023). https://doi.org/10.33423/jaf.v23i4.6453
- Found by: openalex (`doi:10.33423/jaf.v23i4.6453#bitcoin-rsi-14-70-20-reversal`); text used: full text (https://articlegateway.com/index.php/JAF/article/download/6453/6095), read in memory, references and proofs removed (2,462 characters)
- One of several strategies in this paper: Bitcoin RSI(14) 70/20 reversal: Contrarian rule on daily BTC-USD, long or cash: buy when the 14-day RSI climbs back above 20 after being below it, and sell when it falls back below 70 after being above it (the authors' best daily RSI setting, Table 4). Checked daily.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper defines and tests a daily RSI(14) rule with 70/20 thresholds on Bitcoin, which daily BTC-USD closes can reproduce. It is a contrarian reversal signal, distinct from the trend-following EMA crossover already in the library.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: 0.883, annual return: 0.21039, annual vol: None
- Where: Table 4, column (1), p. 131: best daily RSI strategy rsi(14, 70, 20) on BTC/USDT, in-sample period January 2022 to 14 January 2023. The same table gives an out-of-sample (to June 2023) Sharpe ratio of 2.192 and annualised return of 111.07%.

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 'The Empirical Performance of Trading Strategy', p. 126)
- Rule 2: found in the paper (RSI Strategy, equations (2)-(4), p. 116)
- Rule 3: found in the paper (Discussion of Table 4, p. 131)
- Rule 4: found in the paper (RSI Strategy, p. 117); our own choice: One day below the lower threshold is enough (d = 1); target weight of 1.0.
- Rule 5: found in the paper (Section 'The Empirical Performance of Trading Strategy', p. 126); our own choice: One day above the upper threshold is enough (d = 1).
- Rule 6: found in the paper (Section 'The Empirical Performance of Trading Strategy', p. 126); our own choice: Position size of 100% of NAV instead of one unit; the expected share of time in cash is our estimate.

## Notes from extraction to coding
RSI on day t uses the price changes ending at t, t-1, ..., t-13, so it needs 15 closes; the buy and sell crossings need the RSI of today and yesterday (16 closes). To be stateless and to handle the first decision, replay the signals over all history available at the decision date: the position is long if the most recent signal was a buy, and cash if it was a sell or if there has been no signal. A buy and a sell cannot occur on the same day in practice; if they did, take the sell. Returning the same weight (1.0 or 0.0) every day is equivalent to 'no change' for this single-asset strategy. Do not use Wilder smoothing or a library RSI.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review btc-rsi-reversal-li-2023 --match yes` (or `--match no --note "..."`)
