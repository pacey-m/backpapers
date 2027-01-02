# Price Momentum in Up Markets (`market-state-momentum-hou-2026`)

- Outcome: **published** on 2027-01-02 (AI-generated, unverified)
- Paper: A Tale of Two Anomalies: The Implications of Investor Attention for Price and Earnings Momentum (Kewei Hou, Roger K. Loh, Lin Peng, Wei Xiong, 2026). https://doi.org/10.1287/mnsc.2025.00836
- Found by: openalex (`doi:10.1287/mnsc.2025.00836`); text used: full text (https://www.princeton.edu/~wxiong/papers/momentum.pdf), read in memory, references and proofs removed (8,526 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper's volume-sorted momentum portfolios need turnover data we lack. Its second test, winner-minus-loser price momentum by market state, can be computed in full from stock and index prices, on S&P 500 members.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 5.1); our own choice: S&P 500 members instead of NYSE/AMEX stocks; decision at the last session of the month.
- Rule 2: found in the paper (Section 6); our own choice: SPY as the market proxy; the 24-month version of the two the paper uses.
- Rule 3: found in the paper (Section 5.1); our own choice: Exact month-end endpoints of the window that skips the latest month.
- Rule 4: found in the paper (Section 5.1); our own choice: 100% of NAV on each side.
- Rule 5: found in the paper (Section 6, discussion of Table 8); our own choice: Holding cash in DOWN states.

## Notes from extraction to coding
Build month-end closes as the last available session of each calendar month in the window. With month-ends indexed so that m is the current one, the formation return is P[m-1]/P[m-12]-1 and the market state is SPY[m]/SPY[m-24]-1 >= 0. Only about 25 month-ends are needed. SPY must be excluded from the ranking universe unless it is an index member (it is not). Quintile size is floor(n/5) for both the top and bottom groups; break ties by ticker name. Return zero weights (close all positions) in a DOWN state. Rebalance back to equal weights every month.

## Validation
- Code attempts: 2 (passed on the first try: no)
- Attempt 1 failed: data_coverage: SP500 prices start 2016-01-04 (Alpaca's free history); lookback 506 reaches back further, so use a lookback of at most 502

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review market-state-momentum-hou-2026 --match yes` (or `--match no --note "..."`)
