# Ether-Litecoin Cointegration Pairs Trading on Minute Bars (`eth-ltc-pairs-tadi-2021`)

- Outcome: **failed** on 2027-01-02 (AI-generated, unverified)
- Paper: Evaluation of Dynamic Cointegration-Based Pairs Trading Strategy in the Cryptocurrency Market (Masood Tadi, Irina Kortchmeski, 2021). https://arxiv.org/abs/2109.10662
- Found by: arxiv (`arxiv:2109.10662`); text used: full text (https://arxiv.org/html/2109.10662), read in memory, references and proofs removed (4,771 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper tests a fixed ETH futures and LTC pair, both priced in bitcoin, with a one-day Z-score window on minute data, and our one-minute crypto bars can copy it closely. The authors' headline basket needs coins we lack intraday, so it is listed as a separate loose strategy.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: 3.11, annual return: 0.843, annual vol: 0.2708
- Where: Table VI, row ETH(F)-LTC, columns 12-14 (annual pairs return, standard deviation and Sharpe ratio): third scenario, fixed pair over the 39 trading weeks on BitMEX data.

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 6, third scenario)
- Rule 2: found in the paper (Section 4, Data Source); our own choice: Carrying the last price over missing minutes.
- Rule 3: found in the paper (Section 4, Data Source); our own choice: 90 days as three months and a 00:00 UTC week boundary.
- Rule 4: found in the paper (Section 6, third scenario); our own choice: A constant, one lagged difference and the eigenvector with the largest eigenvalue.
- Rule 5: found in the paper (Section 6, third scenario)
- Rule 6: found in the paper (Section 6, thresholds paragraph)
- Rule 7: found in the paper (Section 6, thresholds paragraph); our own choice: Reversal on an opposite signal and closing at week end.
- Rule 8: found in the paper (Section 7, third scenario); our own choice: Split in proportion to unit values, with gross exposure of 100% of NAV.
- Rule 9: found in the paper (Section 3, Market Structure); our own choice: Reproducing bitcoin-priced positions with US dollar pairs and an offsetting BTC-USD position.

## What a second reading of the paper found
Sent back for correction before the code was written.

- Rules build scenario 1 (one pair), but the authors favour scenario 2, computable with USD, ETH and LTC in bitcoin. Each week, build one basket from Johansen coefficients (p<10%), choosing the shortest half-life, preferring unit value below 1 XBT (at most 3). Keep the same Z-score window, entry and exit. (the paper: "the second scenario has the Sharpe ratio of 7.94 outperforms the first scenario")

## Notes from extraction to coding
Use 1-minute bars and decision times at every minute in UTC: "00:01" to "23:59" plus "close" (24:00). Request at least 91 days of minute history.

This is about 1,440 calls a day, so compute the weekly weights once and cache them, and update the rolling mean, standard deviation and position state incrementally where possible. The result must equal a fresh run of the entry/exit state machine from the week start.

The bar closing Tuesday 24:00 is the last formation bar: at that decision send zero weights. Signals with the new weights start with the bar closing Wednesday 00:01.

Align the three series on a full minute grid and forward fill. Skip a week (stay flat) if fewer than 80% of the formation minutes have real bars for all three instruments.

Johansen with numpy: let R0 be the residuals of dP_t, and R1 the residuals of P_{t-1}, each regressed on [1, dP_{t-1}]. Form S00, S11 and S01 = R0'R1/T. Take the eigenvector of inv(S11) * S01' * inv(S00) * S01 with the largest eigenvalue (real parts). Eigenvector sign does not affect trading because the entry rule is symmetric. Keep the signs of the two elements relative to each other, even if both are the same. If the smallest absolute element is numerically zero, stay flat that week.

Treat a zero or non-finite standard deviation as no signal. Return 'no change' when the position state is unchanged. Leg weights are fixed by the prices at the entry bar. Gross in dollar instruments after netting is at most 2.

## Validation
- Code attempts: 2 (passed on the first try: no)
- Attempt 1 failed: speed: the whole backtest did not finish within 20 minutes. weights() does too much at each decision: return early when nothing can change, cut the window to the rows needed, and work on numpy arrays (to_numpy, reduceat) instead of pandas groupby, apply or loops over rows
- Attempt 2 failed: speed: the whole backtest did not finish within 20 minutes. weights() does too much at each decision: return early when nothing can change, cut the window to the rows needed, and work on numpy arrays (to_numpy, reduceat) instead of pandas groupby, apply or loops over rows

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review eth-ltc-pairs-tadi-2021 --match yes` (or `--match no --note "..."`)
