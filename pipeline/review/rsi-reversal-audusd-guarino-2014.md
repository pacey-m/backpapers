# Smoothed RSI Overbought/Oversold Reversal on AUD/USD (`rsi-reversal-audusd-guarino-2014`)

- Outcome: **published** on 2027-01-02 (AI-generated, unverified)
- Paper: Forex Trading System Development (Michael James Guarino, Michael Raymond Poon, Austin Robert Alibozek, 2014). https://digitalcommons.wpi.edu/iqp-all/1352
- Found by: openalex (`title:forex trading system development#smoothed-rsi-overbought-oversold-reversal`); text used: full text (http://digital.wpi.edu/downloads/vh53ww095), read in memory, references and proofs removed (12,476 characters)
- One of several strategies in this paper: Smoothed RSI overbought/oversold reversal: The Strategy II EasyLanguage code: take a 5-bar average of the 10-bar RSI, go long when it crosses above 30 and short when it crosses below 70, with a trailing stop. Run on daily bars on AUD_USD, the pair that author traded most.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The appendix gives complete code for a smoothed-RSI stop-and-reverse rule, and daily AUD/USD data can run it. Its reversal signal is distinct from the MACD trend entry, but the paper gives no bar interval and no backtest result for this code.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 4.2, Strategy II Process); our own choice: Daily bar interval is not stated in the paper.
- Rule 2: found in the paper (Appendix D, EL Strategy II, inputs); our own choice: The RSI formula is TradeStation's built-in function, which the code calls but does not spell out.
- Rule 3: found in the paper (Appendix D, EL Strategy II)
- Rule 4: found in the paper (Appendix D, EL Strategy II)
- Rule 5: found in the paper (Appendix D, EL Strategy II)
- Rule 6: found in the paper (Appendix D, EL Strategy II); our own choice: Holding until reversal follows from TradeStation order semantics, as the code has no other signal exit.
- Rule 7: found in the paper (Section 4.2, Strategy II Process); our own choice: Size of 100% of NAV is our translation of one standard lot.
- Rule 8: found in the paper (Appendix D, EL Strategy II)

## Notes from extraction to coding
Stateless implementation: on each call, recompute the RSI and its 5-value average over the whole AUD_USD close series received, and find the most recent crossing (above 30 gives +1, below 70 gives -1; if both happened on one bar, the long takes precedence). Drop missing values first. The signal line needs 5 RSI values, and a crossing needs two consecutive signal-line values. Crossings before 2018 set the position held at the start of the backtest. Return the new weight only when the target direction differs from the current holding; otherwise return 'no change', as the original holds a fixed number of units. Do not add a stop: the coded 3.00 trailing amount can never be reached.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review rsi-reversal-audusd-guarino-2014 --match yes` (or `--match no --note "..."`)
