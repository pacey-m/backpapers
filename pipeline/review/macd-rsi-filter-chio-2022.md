# MACD Confirmation of RSI Oversold and Overbought on S&P 500 Stocks (`macd-rsi-filter-chio-2022`)

- Outcome: **published** on 2027-01-02 (AI-generated, unverified)
- Paper: A comparative study of the MACD-base trading strategies: evidence from the US stock market (Pat Tong Chio, 2022). https://arxiv.org/abs/2206.12282
- Found by: arxiv (`arxiv:2206.12282#macd-with-rsi-filter`); text used: full text (https://arxiv.org/pdf/2206.12282), read in memory, references and proofs removed (9,682 characters)
- One of several strategies in this paper: MACD with RSI filter: Per US stock, daily, long only: buy when MACD(12,26) is above its 9-day signal line and the 14-day RSI condition over the last six days meets the oversold threshold of 35; sell when MACD is below the signal line and the RSI condition meets the overbought threshold of 70.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper defines and backtests a MACD and RSI entry/exit rule on individual US stocks that needs only daily closes. It is an oversold-to-overbought reversal trade, distinct from the crossover-following VPVMA entry already in the library.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: 0.41, annual return: None, annual vol: None
- Where: Table 5, Panel C (S&P 500), MACD&RSI row, SR column (section 3.2.3), 2015 to August 2021, no transaction costs. The paper does not say how the Sharpe ratio is aggregated across stocks or whether it is annualised.

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 1.3, Assumptions); our own choice: Equal 1/N slices of one portfolio and S&P 500 membership as of each date.
- Rule 2: found in the paper (Section 2.1)
- Rule 3: found in the paper (Section 2.3)
- Rule 4: found in the paper (Section 3.2.3, Table 4); our own choice: Reading the six-day condition as met on at least one of the six days.
- Rule 5: found in the paper (Section 2.3); our own choice: Reading the six-day condition as met on at least one of the six days.
- Rule 6: found in the paper (Section 1.3, Assumptions); our own choice: Selling stocks that leave the index.
- Rule 7: found in the paper (Section 1.3, Assumptions); our own choice: Resetting to equal slices only when the set of holdings changes.

## Notes from extraction to coding
Compute indicators per stock on its own non-missing closes. Use exponential averages with adjust=False (seeding with a simple mean as TA-Lib does is also fine), and require at least 35 closes before any signal. If the average loss is 0, RSI = 100; if both averages are 0, treat RSI as 50. The buy and sell conditions cannot both be true on the same day. Derive the state statelessly: mark +1 on buy days and 0 on sell days, forward-fill over the full price history passed in (including dates before the stock joined the index), and fill the start with 0. Weight = state / N for current members, where N counts the member columns with a close on the decision date. Members without a close that day get no new signal and keep their state. Return 'no change' only if the set of held members is the same as on the previous session; on the first decision, always return weights. Gross exposure never exceeds 1.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review macd-rsi-filter-chio-2022 --match yes` (or `--match no --note "..."`)
