# S&P 500 Futures: 10-Day Range Breakout with a 3% Band and 5-Day Lock (`sp500-range-breakout-10d-goulet-2004`)

- Outcome: **published** on 2027-01-02 (AI-generated, unverified)
- Paper: Gauging the Success of Technical Trading Strategies in the S&P 500 Index Futures Market (Martin Goulet, 2004). http://hdl.handle.net/1866/249
- Found by: openalex (`title:gauging the success of technical trading strategies in the s p 500 index futures market#10-day-trading-range-breakout-3-band-5-day-hold`); text used: full text (https://umontreal.scholaris.ca/server/api/core/bitstreams/4fc2c366-9b1f-4486-ae96-0b49c15bdd0e/content), read in memory, references and proofs removed (2,400 characters)
- One of several strategies in this paper: 10-day trading range breakout (3% band, 5-day hold): Table 7, rule 977: on S&P 500 futures (ES=F), checked daily, go long when the close breaks more than 3% above the recent 10-day closing high and short when it breaks more than 3% below the recent 10-day closing low. Each position has a fixed holding period of 5 days, during which other signals are ignored.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. Rule 977 is fully specified in Table 7 and the algorithm section, and needs only daily S&P 500 futures closes. It is a price-range breakout with a holding lock, a different rule family from the two moving-average entries already in the library.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Table 7, specifications of the nine best rules)
- Rule 2: found in the paper (Section V, Empirical Analysis)
- Rule 3: found in the paper (Algorithm & Parameters, parameters of technical trading rules)
- Rule 4: found in the paper (Algorithm & Parameters, basic trading range break)
- Rule 5: found in the paper (Algorithm & Parameters, basic trading range break)
- Rule 6: found in the paper (Algorithm & Parameters, parameters of technical trading rules); our own choice: Exact session count of the lock; a same-direction signal does not restart it.
- Rule 7: found in the paper (Section II, Technical Trading in Futures); our own choice: Applying this also after the fixed holding period ends; replay over the available history.
- Rule 8: found in the paper (Section V, Empirical Analysis); our own choice: Position size of 100% of NAV in notional terms.

## What a second reading of the paper found
Sent back for correction before the code was written.

- The rules take highs, lows and breakouts from ES=F daily closes without requiring roll adjustment. The paper (Section V) splices each contract's own returns into an artificial price series, so roll gaps never create or suppress signals. Compute the 10-day range and 3% breakout on that roll-adjusted return-spliced series. (the paper: "a new “artificial” series of Futures prices is created")

## Notes from extraction to coding
Use an expanding window (all history so far) and replay the state machine from the first row on every call, so the function is stateless. The ES=F series from the engine is already back-adjusted so that every daily return is a real single-contract return. It matches the paper's return-spliced series up to a constant factor, so no further splicing is needed; do not use unadjusted front-contract prices. The 10-session high and low are rolling max and min of closes shifted by one row. The lock is counted in sessions from the signal session d (not from the engine's fill date): a position change is allowed only if the current index minus d is at least 5. Return the target weight (+1, -1 or 0) when it differs from what is currently held, including on the first backtest day when the replayed state is already non-zero; otherwise return 'no change'. Signals are rare, so long stretches without any trade are expected.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review sp500-range-breakout-10d-goulet-2004 --match yes` (or `--match no --note "..."`)
