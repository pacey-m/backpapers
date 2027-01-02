# MACD Histogram Turning Points on S&P 500 Stocks (`macd-histogram-turn-chio-2022`)

- Outcome: **published** on 2027-01-02 (AI-generated, unverified)
- Paper: A comparative study of the MACD-base trading strategies: evidence from the US stock market (Pat Tong Chio, 2022). https://arxiv.org/abs/2206.12282
- Found by: arxiv (`arxiv:2206.12282#macd-histogram-turning-point`); text used: full text (https://arxiv.org/pdf/2206.12282), read in memory, references and proofs removed (9,682 characters)
- One of several strategies in this paper: MACD histogram turning point: Per US stock, daily, long only: buy when the MACD(12,26,9) histogram has been below zero for three days with the middle day the lowest; sell when it has been above zero for three days with the middle day the highest.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper fully defines a daily buy and sell rule on turning points of the MACD histogram and reports results for S&P 500 stocks, all computable from daily closes. It is a turning-point reversal signal, distinct from the two entries already built from this paper.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: 0.31, annual return: None, annual vol: None
- Where: Table 1, Panel C (S&P 500), MACDhist row (also repeated in the text of Section 3.2.1 context): Sharpe 0.31, win rate 0.66, maximum drawdown 0.45, 2015 to August 2021, before transaction costs. The paper does not say how the per-stock results are aggregated.

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 1.3, Research Design); our own choice: Point-in-time membership and the use of the S&P 500 panel only
- Rule 2: found in the paper (Section 2.1); our own choice: EMA seeding at the first close and the 34-close warm-up
- Rule 3: found in the paper (Section 2.1, signal rule c) Histogram)
- Rule 4: found in the paper (Section 2.1, signal rule c) Histogram)
- Rule 5: found in the paper (Section 1.3, Assumptions); our own choice: Counting signals from before the backtest start
- Rule 6: found in the paper (Section 1.3, Assumptions); our own choice: Combining the per-stock accounts into equal 1/N slots reset each session
- Rule 7: found in the paper (Section 1.3, Assumptions); our own choice: Execution at the next session's close

## Notes from extraction to coding
Compute on the whole price history received. Per column, use ewm(span=n, adjust=False) on the closes with missing values dropped (or ignore_na=True) so that gaps do not create artificial values; the three histogram values are the stock's last three available sessions. Mask H before the 34th available close, so the first possible signal is at the 36th. Ties in the min/max count as satisfying the condition (<= and >=), but all three values must be strictly below or above zero. Buy and sell cannot both be true on the same day. Vectorised approach: build a frame with +1 on buy days, 0 on sell days and NaN otherwise, forward-fill it, and take the last row (NaN = not held). Non-members and stocks without a close on the decision date get weight 0. Return the full target weight vector every session.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review macd-histogram-turn-chio-2022 --match yes` (or `--match no --note "..."`)
