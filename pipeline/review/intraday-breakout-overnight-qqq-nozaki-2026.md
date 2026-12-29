# Time-Shared Nasdaq-100 Intraday Breakout and Overnight Trades (`intraday-breakout-overnight-qqq-nozaki-2026`)

- Outcome: **published** on 2026-12-29 (AI-generated, unverified)
- Paper: Time-Sharing Intraday Momentum and Overnight Anomalies on the Nasdaq-100: An Evaluation on Pre-2019 Data (Akihiro Nozaki, 2026). https://doi.org/10.5281/zenodo.25528851
- Found by: openalex (`doi:10.5281/zenodo.25528851`); text used: full text (https://zenodo.org/records/25528852/files/Nasdaq100_Momentum_Pre2019_rev2.pdf), read in memory, references and proofs removed (2,693 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. All five components use only QQQ and SMH one-minute prices and volume plus public calendars, which the intraday engine can handle. The paper's own pre-2019 replay already runs without the unavailable morning forecast and ten-second quotes.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: 1.09, annual return: 0.1801, annual vol: None
- Where: Table 1, replay B (Aug 2015 - Dec 2018, v12, no morning forecast, costs at 2019-2026 price levels), the version closest to these rules. Return is arithmetic on fixed capital and Sharpe is not net of the risk-free rate. Table 4 gives Sharpe 0.32 and 5.30% a year at historical price levels. The in-sample development period (2019-2026) shows Sharpe 2.07 and 41.69%.

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 4, p. 3); our own choice: 5-minute decision grid
- Rule 2: found in the paper (Appendix I.2, p. 13)
- Rule 3: found in the paper (Section 4.1, p. 3)
- Rule 4: found in the paper (Appendix I.1, p. 12); our own choice: The date lists as written out; R = 1 after 2026 until extended
- Rule 5: found in the paper (Appendix I.1 and Table I.1, pp. 12-13)
- Rule 6: found in the paper (Appendix I.1, factor table, p. 12)
- Rule 7: found in the paper (Appendix I.1, p. 12)
- Rule 8: found in the paper (Appendix I.1, p. 12)
- Rule 9: found in the paper (Appendix I.2, Exit priority, p. 13); our own choice: Checked every 5 minutes instead of every minute
- Rule 10: found in the paper (Appendix I.2, Scheduled checks, p. 13); our own choice: Wait continues if the exit condition persists
- Rule 11: found in the paper (Appendix I.2, Other minutes, p. 13); our own choice: Checked every 5 minutes instead of every minute
- Rule 12: found in the paper (Appendix I.2, p. 13)
- Rule 13: found in the paper (Appendix I.3, D4, p. 14)
- Rule 14: found in the paper (Appendix I.3, Swing priority, p. 14); our own choice: Signals evaluated one minute before the close
- Rule 15: found in the paper (Section 4.2, p. 4 and Appendix I.3)
- Rule 16: found in the paper (Appendix I.3, Gap and partial exit, p. 14); our own choice: Gap stop decided at 09:31
- Rule 17: found in the paper (Section 4.3, p. 4)
- Rule 18: found in the paper (Section 4.4, p. 4); our own choice: The list of statement dates
- Rule 19: found in the paper (Section 4.5, p. 4)

## What a second reading of the paper found
Sent back for correction before the code was written.

- The FOMC list starts in 2018, so pre-FOMC SMH trades vanish in any earlier backtest years. The paper's ETF replay runs from August 2015 with 27 added FOMC dates. Add the scheduled statement dates for 2015-2017, and for any earlier years backtested. (the paper: "We add 27 FOMC, 41 CPI and 40")
- CPI-day halving of the risk target is dropped, and payroll days are approximated. The paper halves on actual CPI and payroll release dates. These are public BLS schedules that can be hard-coded like the FOMC dates. Use both actual calendars, with R = 0.5 once if both fall together. (the paper: "halving the target on CPI or payroll dates.")
- The vehicle-switch SMH repricing omits the paper's share-scale rule. With split-adjusted data, pre-split share counts and per-share costs are doubled relative to the paper, which can flip the QQQ/SMH choice. For intraday SMH conversion, double split-adjusted SMH prices before May 5, 2023. (the paper: "double archived prices before May 5, 2023 to restore the pre-split")

## Notes from extraction to coding
Use 1-minute bars if the engine can supply enough history, and derive the daily open, close and volume from them. The needed history is 200 closes for the SMA and about 313 sessions of volume for V. Early in the backtest, use whatever valid ratios exist (at least 100).

The 5-minute decision grid gives the price as the close of the minute ending at that time (the 10:00 price is the 09:59 bar close). On early-close days, drop checks after the close. Scheduled checks end before the penultimate bar, close-1 is 12:59, and the last-hour signal uses times relative to the close.

The close-1 call handles both flattening the intraday position and opening swing positions, so return the combined target. An intraday SMH position and a new SMH swing position net into one SMH target. The new swing lot's entry price is the close.

The close call only sets SMH to 0 if the SMH holding is a pre-FOMC or last-hour lot, so that it fills at the next open. It must leave QQQ RSI and pre-holiday positions unchanged ('no change').

Swing state (which label QQQ carries, gap-stop days, first-session halving) and the 60-session shadow simulation must be reproducible from history. Recompute them deterministically and cache by date for speed. The shadow simulation respects the same blocking of intraday trading by RSI or holiday holdings. It uses the same 5-minute grid and fills at the decision price.

Return 'no change' whenever no entry, exit or reversal occurs, so weights are not rebalanced during a holding.

The fee formula only feeds the signals (early exit and vehicle switch). Do not deduct it from returns.

The SMH doubling before 2023-05-05 assumes the engine's SMH bars are split-adjusted. It applies only to the share count and fee calculation in the vehicle switch, not to traded weights or the stop.

Hard-code the CPI, payroll and FOMC date lists in rules 4 and 18.

The exchange had special closures on 2018-12-05 and 2025-01-09. Treat them as non-sessions, known in advance.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review intraday-breakout-overnight-qqq-nozaki-2026 --match yes` (or `--match no --note "..."`)
