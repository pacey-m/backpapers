# Aether Pulse: Six-Hour Channel Breakouts in Bitcoin and Ether (`crypto-breakout-nehrebetius-2026`)

- Outcome: **published** on 2027-01-02 (AI-generated, unverified)
- Paper: RiskAnalysisVector: a trade-filtering layer for rule-based crypto and FX strategies — a 12-month own-account study (Dom Inwestycyjny Nehrebetius S.A., 2026). https://doi.org/10.5281/zenodo.24573856
- Found by: openalex (`doi:10.5281/zenodo.24573856#aether-pulse-crypto-breakout-momentum`); text used: full text (https://zenodo.org/records/24575385/files/report.pdf), read in memory, references and proofs removed (1,807 characters)
- One of several strategies in this paper: Aether Pulse crypto breakout momentum: BTC-USD and ETH-USD breakouts of a 7-day channel on intraday bars (6-hour candles in the report), with an above-average volume filter, a 2x ATR(14) trailing stop, 1% risk per trade, size halved when volatility doubles and leverage up to 1.5x.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. Aether Pulse is a stated rule-based breakout strategy with a reported result, and BTC and ETH intraday bars with volume are available. Its ML filter and several exit details cannot be rebuilt, so this is a loose copy; it differs from the library's FX reversal and equity-index trend entries.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: 1.704, annual vol: 0.476
- Where: Table 1, Aether Pulse: own-account results 2025-12-01 to 2026-11-26, before the profit-share fee, with the RiskAnalysisVector filter active; volatility is annualised from monthly returns. No Sharpe ratio is reported.

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 5.1, Aether Pulse); our own choice: Candle alignment in UTC and hourly decision times for stop checks.
- Rule 2: found in the paper (Section 5.1, Aether Pulse); our own choice: Channel from highs and lows of the prior 28 candles, with a close beyond the band as the breakout.
- Rule 3: found in the paper (Section 5.1, Aether Pulse); our own choice: Period means six-hour candles, and the current candle is excluded from the average.
- Rule 4: found in the paper (Section 5.3); our own choice: Short entry is the mirror image of the long breakout.
- Rule 5: found in the paper (Section 5.1, Aether Pulse); our own choice: ATR measured on six-hour candles with Wilder smoothing; weight fixed at entry.
- Rule 6: found in the paper (Section 5.1, Aether Pulse); our own choice: Cap applied to the combined absolute weights of both coins.
- Rule 7: found in the paper (Section 5.1, Aether Pulse exits); our own choice: Ratchet on six-hour closes, trigger on hourly closes, no same-decision re-entry.
- Rule 8: found in the paper (Section 5.1, Aether Pulse exits); our own choice: Momentum dying defined as a valid opposite breakout, which also reverses the position.
- Rule 9: found in the paper (Section 5.1, Aether Pulse exits); our own choice: Volatility is ATR over close compared with its value at entry, halved once.

## Notes from extraction to coding
Use 60-minute bars and aggregate them into six-hour UTC candles: open = first open, high = max, low = min, close = last close, volume = sum. Use only completed bars, and check whether bar timestamps mark the start or the end of the interval. Build a candle from whatever hourly bars exist; skip it if none exist.

Warm-up: require at least 100 completed six-hour candles. Seed Wilder ATR with the simple mean of the first 14 true ranges in a trailing window of 100 candles.

Keep per-asset state: direction, entry weight (before the cap), ATR/close at entry, highest or lowest six-hour close since entry, stop level and halved flag.

Order at each decision, per asset:
1. If in a position and a six-hour candle just completed, update the extreme close and ratchet the stop.
2. Check the latest hourly close against the stop. If hit, go flat and do nothing else for that asset at this decision. At a six-hour close, compare against the stop as it stood before this candle's update, then ratchet if still open.
3. Otherwise, at a six-hour close, reverse on a valid opposite breakout.
4. Otherwise apply the one-time halving.
5. If flat at a six-hour close, enter on a valid breakout.

Return 'no change' when neither asset's position changes. When one changes, return the other's stored target weight, then apply the 1.5 cap to the output weights. A same-direction breakout while already in a position does nothing (no pyramiding). Skip entry if ATR is zero or missing.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review crypto-breakout-nehrebetius-2026 --match yes` (or `--match no --note "..."`)
