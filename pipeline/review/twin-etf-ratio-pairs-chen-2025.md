# Thirty Fixed ETF Pairs: Price-Ratio Reversion with a Monthly Stationarity Check (`twin-etf-ratio-pairs-chen-2025`)

- Outcome: **published** on 2027-01-02 (AI-generated, unverified)
- Paper: Cointegration-based pairs trading: identifying and exploiting similar exchange-traded funds (Kezhong Chen, Constantinos Alexiou, 2025). https://doi.org/10.1057/s41260-025-00416-0
- Found by: openalex (`doi:10.1057/s41260-025-00416-0#30-fixed-etf-pairs-with-monthly-cointegration-re-check`); text used: full text (https://link.springer.com/content/pdf/10.1057/s41260-025-00416-0.pdf), read in memory, references and proofs removed (7,264 characters)
- One of several strategies in this paper: 30 fixed ETF pairs with monthly cointegration re-check: Daily pairs trading on the 30 pairs of Table 1 (for example SPY/IVV, XLE/VDE, SLV/GLD, TLT/IEF, EMB/PCY): each month re-test the price ratio for stationarity on the last 12 months, open at a ratio z-score beyond ±2, close short-ratio trades at 0.75 and long-ratio trades at -0.5, with equal share numbers in both legs.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper states and tests daily price-ratio pairs trading on 30 fixed ETF pairs, and every signal can be computed from daily adjusted closes of the same funds. It differs from the entry already in the library in its universe, thresholds and exits, and it has no volatility regime switch.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: 0.28, annual return: None, annual vol: None
- Where: Results, 'Portfolio with equal share number' (p. 471-473) and Fig. 4: 30-pair portfolio, z-score threshold 2, equal share numbers, no transaction costs, 2000-2024; total profit 1.01% over the whole period.

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Research methodology, Data selection, and Table 1)
- Rule 2: found in the paper (Theoretical basis of the price ratio method, Eq. 2)
- Rule 3: found in the paper (Theoretical basis of the price ratio method); our own choice: One lag with a constant, the 5% level (-2.87), and the window ending at the previous month-end
- Rule 4: found in the paper (Implementation of the trading strategy, Trading Period); our own choice: A failed pair may resume after a later pass; open trades are closed when the pair fails
- Rule 5: found in the paper (Implementation of the trading strategy, Formation Period; Eqs. 3-5); our own choice: Rolling window of 252 sessions for the z-score
- Rule 6: found in the paper (Signal Generation, Opening Signal)
- Rule 7: found in the paper (Signal Generation, Closing Signal); our own choice: Immediate reversal if z is already beyond the opposite entry threshold
- Rule 8: found in the paper (Method 1: Equal share number); our own choice: Equal 1/30 of NAV per pair and netting of shared tickers
- Rule 9: found in the paper (Strategy execution and PnL calculation); our own choice: Execution at the next session's close and no resizing between trade events

## Notes from extraction to coding
Instruments: there are 57 unique tickers. XLK appears in three pairs (XLK/VGT, QQQ/XLK, FTEC/XLK) and IEF in two (TLT/IEF, IEF/SHY), so net the weights by ticker. Check that the instruments list matches the pairs exactly.

State: rebuild each pair's state (flat, long ratio, short ratio, plus entry date) deterministically by walking the available history from its first date, starting flat. Do not rely on the engine's per-ticker entry price, because tickers are shared between pairs.

Monthly test: for a decision date, the window ends at the last date in the price index whose (year, month) is earlier than the decision date's. Solve the regression with numpy least squares and use the ordinary OLS standard error with n minus 3 degrees of freedom. Caching results by month-end date is fine.

Weights: return the full weight vector when any pair's state differs from the previous session, otherwise 'no change'. At the first decision of the backtest, return the weights of any trades already open in the rebuilt state, even if nothing changed that day.

Edge cases: a zero or NaN standard deviation or a missing price gives no new signal. Gross exposure stays near 1 at most; scale down only if it would exceed the engine limit of 2.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review twin-etf-ratio-pairs-chen-2025 --match yes` (or `--match no --note "..."`)
