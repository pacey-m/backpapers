# Trend-Filtered MACD Crossover in Major Currencies (`macd-momentum-fx-guarino-2014`)

- Outcome: **published** on 2027-01-02 (AI-generated, unverified)
- Paper: Forex Trading System Development (Michael James Guarino, Michael Raymond Poon, Austin Robert Alibozek, 2014). https://digitalcommons.wpi.edu/iqp-all/1352
- Found by: openalex (`title:forex trading system development`); text used: full text (http://digital.wpi.edu/downloads/vh53ww095), read in memory, references and proofs removed (12,476 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The report's EasyLanguage appendix specifies a default rule, a MACD crossover entered only in the direction of a 50/200-day moving-average trend. It can be run on daily G10 rates for the pairs the strategy's author traded.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 4.1, Strategy I Process (risk management paragraph); Appendix C, Strategy I Trading Log); our own choice: The choice of the five pairs from the trading log and the fixed 20% slot per pair.
- Rule 2: our own choice: Daily bars.
- Rule 3: found in the paper (Appendix D, EL Strategy I, inputs)
- Rule 4: found in the paper (Appendix D, EL Strategy I, comment on case 1)
- Rule 5: found in the paper (Appendix D, EL Strategy I, case 1, bullish setup); our own choice: The previous close stands in for the open.
- Rule 6: found in the paper (Appendix D, EL Strategy I, case 1, bearish setup); our own choice: The previous close stands in for the open.
- Rule 7: found in the paper (Appendix D, EL Strategy I, case 1, long exit inside the bullish block)

## What a second reading of the paper found
Sent back for correction before the code was written.

- Rules use momentum mode 2, dropping the trend filter. The code defaults to mode 1, computable daily and matching 4.1's long-term-trend emphasis. Long: SMA50 above SMA200, MACD cross up, bar t-1 up. Short: SMA50 below SMA200, cross down, bar t-1 down. Exits stay on any opposite cross. (the paper: "Case uses moving average bias to filter long or short positions")

## Notes from extraction to coding
EMAs are recursive over all history available up to the decision date, seeded with the first value (pandas ewm(span=n, adjust=False)). The signal line is the same recursion applied to the MACD series.

Rebuild each pair's state deterministically by walking through history from the first day that has a 200-day average, starting flat. On a bullish day: a cross up with an up bar at t-1 sets state +1; a cross down sets state 0 only if the state is +1. On a bearish day: a cross down with a down bar at t-1 sets state -1; a cross up sets state 0 only if the state is -1. In all other cases carry the state. In particular, a short survives a cross down or an unconfirmed cross up in a bullish trend, and a long survives the mirror cases in a bearish trend; this follows the nesting in the paper's code.

An unchanged close is neither an up bar nor a down bar. Return 'no change' on days when no pair's state differs from the previous day's. Otherwise return all five weights (0.2 times state). On the first decision date of the backtest, return the reconstructed states.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review macd-momentum-fx-guarino-2014 --match yes` (or `--match no --note "..."`)
