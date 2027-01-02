# S&P 500 Futures: 200-Day Moving Average with a 4% Band (`sp500-futures-ma-band-goulet-2004`)

- Outcome: **published** on 2027-01-02 (AI-generated, unverified)
- Paper: Gauging the Success of Technical Trading Strategies in the S&P 500 Index Futures Market (Martin Goulet, 2004). http://hdl.handle.net/1866/249
- Found by: openalex (`title:gauging the success of technical trading strategies in the s p 500 index futures market`); text used: full text (https://umontreal.scholaris.ca/server/api/core/bitstreams/4fc2c366-9b1f-4486-ae96-0b49c15bdd0e/content), read in memory, references and proofs removed (2,400 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The thesis defines and tests filter, breakout and moving-average rules on S&P 500 index futures, and daily futures closes are enough to compute them. The entry is the first of the nine best rules it specifies in full (Table 7), a 200-day moving-average rule with a 4% band.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section V, Empirical Analysis (data description))
- Rule 2: found in the paper (Table 7, Specifications of the Nine Best Rules)
- Rule 3: found in the paper (Algorithm & Parameters, Basic Moving Average Rule)
- Rule 4: found in the paper (Algorithm & Parameters, Basic Moving Average Rule)
- Rule 5: found in the paper (Algorithm & Parameters, Basic Moving Average Rule); our own choice: Starting flat before the first signal.
- Rule 6: found in the paper (Section V, Empirical Analysis); our own choice: Exposure of 100% of NAV, execution at the next close and no resizing between signals.

## Notes from extraction to coding
Replay the state machine over all history up to the decision date: state starts at 0, becomes +1 when close > 1.04*SMA200, -1 when close < 0.96*SMA200, and is otherwise unchanged. SMA200 covers the last 200 closes including the current one. Return new weights only when the state differs from the position currently held (including the first decision of the backtest, which must take the replayed state); otherwise return 'no change'. Use ratios on the back-adjusted series only, never absolute price levels.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review sp500-futures-ma-band-goulet-2004 --match yes` (or `--match no --note "..."`)
