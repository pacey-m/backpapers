# Bollinger Lower-Band Rebound Longs on 15-Minute Crypto Bars in Six UTC Hours (`bb-lowerband-reversion-15m-liu-2026`)

- Outcome: **published** on 2027-01-01 (AI-generated, unverified)
- Paper: A Bollinger-Band Mean-Reversion Long Strategy on 15-Minute OKX Perpetual Futures: Signal Construction, Quality Tiers, and Out-of-Sample Decay (Junhao Liu, DeepSeek Harness, 2026). https://doi.org/10.5281/zenodo.24807120
- Found by: openalex (`doi:10.5281/zenodo.24807120`); text used: full text (https://zenodo.org/records/24807121/files/paper_en.pdf), read in memory, references and proofs removed (4,715 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper states its long-only rule completely (filters, quality tiers, sizing, stop, target, time exit) and reports per-trade results. It can be computed from 15-minute crypto bars on the two of its ten main coins that we have intraday, with position sizes scaled by one constant to fit the engine's leverage limit.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 2.3); our own choice: Taking the hour from the candle's opening time.
- Rule 2: found in the paper (Section 4.2, item 11)
- Rule 3: found in the paper (Section 4.2, item 12); our own choice: Seeding of the Wilder average.
- Rule 4: found in the paper (Section 4.2, item 13)
- Rule 5: found in the paper (Section 4.2, item 14); our own choice: Starting values of K and D and the zero-range case.
- Rule 6: found in the paper (Section 4.2, item 15); our own choice: Seeding of the Wilder average.
- Rule 7: found in the paper (Section 4.2, item 16)
- Rule 8: found in the paper (Abstract)
- Rule 9: found in the paper (Appendix B, pseudocode)
- Rule 10: found in the paper (Section 4.7, pseudocode, step 9); our own choice: Dividing every position by 48 to fit the engine's leverage limit.
- Rule 11: found in the paper (Section 4.4); our own choice: Detecting a touch at the end of each 15-minute candle and selling at market.
- Rule 12: found in the paper (Section 4.5)
- Rule 13: our own choice: One position per coin, no re-entry at the exit decision and no resizing while held.

## What a second reading of the paper found
Sent back for correction before the code was written.

- Rules weight each trade only by tier multiple (0.5 × m), dropping the paper's risk-based sizing (§4.5): notional = m × min(risk cap/stop %, leverage cap). Size should be proportional to that, scaled by one constant to fit the engine's limits, so tighter stops and higher risk-cap tiers (5/9/9/12%) get larger positions. (the paper: "notional = tier.m * min(risk_budget / s, tier.lev_cap * equity)")

## Notes from extraction to coding
Use 15-minute bars. Decision times are every quarter hour: "00:15", "00:30", ..., "23:45" and "close". Entries are tested only at the 24 times listed in rule 1; exits at all 96. Crypto trades every day, so windows and the 96-candle return run across midnight.

Compute indicators on the sequence of available candles, rolling over gaps without filling them. Use a trailing window of several hundred candles (for example 500) so the recursive RSI, ATR and KDJ have converged. Do nothing if fewer than 97 candles plus warm-up are available.

Stop, target, tier and the 60-candle clock belong to the signal candle, which is the candle closing at the decision just before the entry fill. Recover it from the position's entry time, or by recomputing from history, and do not anchor the levels on the fill price. Count the 60 candles as 15 hours of clock time if candles are missing.

Check exits only on candles after the signal candle. If a candle touches both stop and target, the action is the same (sell).

The weight is m x min(r / s, L) / 48, with r and s both as fractions (for example r = 0.12, s = 0.005 gives 2 x 24 / 48 = 1.0). The leverage cap never binds because s is at least 0.005. Fix the weight at entry from the signal candle's s.

Return "no change" when neither coin has an entry or exit. When one coin trades, leave the other coin's holding as it is and do not rebalance it back to its entry weight.

The tier volume check uses the uncapped VR. If the 20-candle mean volume is zero, skip the signal.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review bb-lowerband-reversion-15m-liu-2026 --match yes` (or `--match no --note "..."`)
