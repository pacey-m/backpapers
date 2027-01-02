# Monthly RSI 30/70 Reversal on MENA Equity Markets (`rsi-mena-etf-hemdan-2026`)

- Outcome: **failed** on 2027-01-02 (AI-generated, unverified)
- Paper: Testing Weak-Form Market Efficiency in MENA Equity Markets: Evidence from Traditional Econometrics and Machine Learning Approaches (Mostafa Mohamed Hemdan, 2026). https://doi.org/10.64190/abj.2026.82
- Found by: openalex (`doi:10.64190/abj.2026.82`); text used: full text (https://aradojournal.org/index.php/abj/article/download/82/151), read in memory, references and proofs removed (13,371 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper defines and backtests its own monthly RSI 30/70 rule, which can be built on country ETFs for five of its eleven markets; the random forest part states no trading rule or return. This entry is therefore the same strategy as the library's existing 'Monthly RSI 30/70 Rule on MENA Equity Markets', and one of the two should be dropped.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 3.1 Data Collection, p. 177); our own choice: Equal 20% slices held together; only the five markets with a usable ETF.
- Rule 2: found in the paper (Section 3.2.5, p. 179); our own choice: Adjusted ETF closes instead of local index closes.
- Rule 3: found in the paper (Section 3.2.5, p. 179); our own choice: The standard simple-average start of Wilder's recursion and the value of 100 when there are no losses.
- Rule 4: found in the paper (Section 3.2.5, p. 179); our own choice: Keeping the position between signals, starting in cash and never selling short.
- Rule 5: found in the paper (Section 3.2.5, p. 180)

## What a second reading of the paper found
Sent back for correction before the code was written.

- The entry invents a trading rule from Random Forest accuracy scores, but the paper defines and backtests its own. Copy it: monthly 14-period Wilder RSI per market, buy when RSI<30, hold until RSI>70, then exit to cash; apply returns from the following month; compare with buy-and-hold (Sections 3.2.5, 4.6). (the paper: "a buy signal is generated when RSI t < 30")

## Notes from extraction to coding
Rebalance M. Build month-end closes per ETF from the daily history up to the decision date, dropping months before the ETF's first price. The position is path dependent: on each decision date, replay the RSI series from its first value (the 15th month-end close) through the current month-end, starting flat, setting long when RSI < 30 and flat when RSI > 70, and otherwise keeping the state. Use strict inequalities. Signals before 2018 count, so a position opened earlier carries into the backtest. A market with fewer than 15 month-end closes has weight 0. KWT starts in September 2020, so the history requirement should put the start of the backtest around the November 2021 month-end. Return all five weights on every decision date (0.20 or 0).

## Validation
- Code attempts: 1 (passed on the first try: no)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review rsi-mena-etf-hemdan-2026 --match yes` (or `--match no --note "..."`)
