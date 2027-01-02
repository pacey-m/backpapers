# VPVMA: Volume- and Volatility-Weighted MACD on S&P 500 Stocks (`vpvma-chio-2022`)

- Outcome: **published** on 2027-01-02 (AI-generated, unverified)
- Paper: A comparative study of the MACD-base trading strategies: evidence from the US stock market (Pat Tong Chio, 2022). https://arxiv.org/abs/2206.12282
- Found by: arxiv (`arxiv:2206.12282`); text used: full text (https://arxiv.org/pdf/2206.12282), read in memory, references and proofs removed (9,682 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The author's main strategy is a long-only, per-stock timing rule based on a new indicator (VPVMA). It needs only daily open, high, low, close and volume, which we have for point-in-time S&P 500 members.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: 0.45, annual return: None, annual vol: None
- Where: Table 9, Panel C (S&P 500), VPVMA row, p. 33: Sharpe 0.45 (Dow Jones 0.49, Nasdaq 0.52), 2015 to August 2021, no transaction costs, risk-free rate 0. It appears to be an average over single-stock backtests, not the Sharpe ratio of a combined portfolio.

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 1.3, Assumptions); our own choice: S&P 500 point-in-time members as the universe
- Rule 2: found in the paper (Section 4.1)
- Rule 3: found in the paper (Section 4.1)
- Rule 4: found in the paper (Section 4.1); our own choice: population form of the standard deviation
- Rule 5: found in the paper (Section 4.1); our own choice: EMA seeding; long leg uses LVWMA instead of the printed SVWMA
- Rule 6: found in the paper (Section 4.1)
- Rule 7: found in the paper (Section 4.2, note under Table 8)
- Rule 8: found in the paper (Section 4.2, note under Table 8)
- Rule 9: found in the paper (Section 1.3, Assumptions); our own choice: starting flat and testing only the condition relevant to the current state
- Rule 10: found in the paper (Section 1.3, Assumptions); our own choice: equal 1/N slices rebalanced daily; expected share of time in cash

## Notes from extraction to coding
Use open, high, low, close and volume of each member. VWMA needs a full window of 12 or 26 valid bars. Treat days with zero or missing volume or prices as missing. Do not emit signals for a stock until it has at least about 60 valid sessions, so that the EMAs and the 9-day signal average have settled. The state is path dependent: compute VPVMA, its signal line and the buy and sell booleans as full frames, then run the flat/long recursion over dates with vectorised numpy across stocks (state = where(state, ~sell, buy)). If recomputing from the start on every call is too slow, a trailing window of about 504 sessions starting flat gives practically the same states. NaN comparisons must leave the state unchanged. A stock that leaves the index gets weight 0. A new member's state comes from its own price history as supplied. Return the full weight vector every day.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review vpvma-chio-2022 --match yes` (or `--match no --note "..."`)
