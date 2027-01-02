# Time-Shared Nasdaq-100 Intraday Breakout and Overnight Trades (`intraday-breakout-overnight-qqq-nozaki-2026`)

- Outcome: **failed** on 2027-01-02 (AI-generated, unverified)
- Paper: Time-Sharing Intraday Momentum and Overnight Anomalies on the Nasdaq-100: An Evaluation on Pre-2019 Data (Akihiro Nozaki, 2026). https://doi.org/10.5281/zenodo.25528851
- Found by: openalex (`doi:10.5281/zenodo.25528851`); text used: full text (https://zenodo.org/records/25528852/files/Nasdaq100_Momentum_Pre2019_rev2.pdf), read in memory, references and proofs removed (2,693 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper states a complete rule set (v12, Appendix I) for QQQ and SMH that it tests itself, and it can be computed from 1-minute bars plus public event calendars. The morning range forecast cannot be rebuilt, but the authors' own pre-2019 ETF replay also runs with it switched off.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: 1.09, annual return: 0.1801, annual vol: None
- Where: Table 1, row Aug 25, 2015 - Dec 2018: v12 ETF replay B (no morning forecast, minute closes), costs at the 2019-2026 price level, Sharpe not net of the risk-free rate, arithmetic return on fixed capital. At historical prices Table 4 gives 5.30% and Sharpe 0.32; the in-sample 2019-2026 figures (41.69%, 2.07) use the forecast.

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 4, Strategy); our own choice: Decision every minute and fills one minute later are the engine's form of the paper's timing.
- Rule 2: found in the paper (Appendix I.2, Price and band construction)
- Rule 3: found in the paper (Section 4.1, Decisions)
- Rule 4: found in the paper (Section 4.1, Position size; Appendix I.1 step 2)
- Rule 5: found in the paper (Appendix I.1 step 3); our own choice: F fixed at 1, the paper's value when no forecast is available.
- Rule 6: found in the paper (Appendix I.2, Table I.1)
- Rule 7: found in the paper (Appendix I.2, Exit priority); our own choice: Entry price taken as the minute close at the entry decision.
- Rule 8: found in the paper (Appendix I.2, Scheduled checks); our own choice: The wait continues if the exit signal persists at the next check.
- Rule 9: found in the paper (Appendix I.2, Other minutes; Appendix I.4)
- Rule 10: found in the paper (Section 4.1, Timing)
- Rule 11: found in the paper (Section 4.1, Vehicle switch; Appendix I.3); our own choice: Blocked days count as zero in the comparison.
- Rule 12: found in the paper (Section 4, Strategy)
- Rule 13: found in the paper (Appendix I.3, Swing priority and quantity); our own choice: The price one minute before the close stands for the close.
- Rule 14: found in the paper (Section 4.2; Appendix I.3, RSI(2) and Volatility)
- Rule 15: found in the paper (Appendix I.3, Gap and partial exit); our own choice: Gap stop decided at 09:31.
- Rule 16: found in the paper (Section 4.3)
- Rule 17: found in the paper (Section 4.4)
- Rule 18: found in the paper (Section 4.5)
- Rule 19: found in the paper (Section 4, Strategy)

## Notes from extraction to coding
State and data:
- Keep per-session caches (minute closes, open, VWAP, volume, daily close) and compute the noise band, sizing inputs and vehicle choice once per day. Warm up from 2016.
- Keep a label for the held position: intraday, RSI, holiday, FOMC or last hour. Also keep the entry price, the entry session and a flag for a relabelled holding.
- The QQQ-only hypothetical intraday run for the vehicle choice is a separate internal state machine from the live (possibly SMH) position. It must follow the same entry, stop, wait and accelerated-exit rules and the same blocking days. Append its daily SMH-minus-QQQ difference, including zeros.
- Prices before 2023-05-05 are doubled for SMH only if the data are split-adjusted. This affects only share counts and fees in the hypothetical comparison.
- Minute index m = 0 is the 09:30-09:31 bar. Full-day checks are at m = 29, 59, ..., 359. The 10:00 price used for G is the close of the latest first-half-hour bar.
- Rule 10: decide at close-2. Rule 13: decide at close-1. At 'close', set SMH to 0 if the label is FOMC or last hour.
- The pre-holiday and FOMC tests need the next sessions from a calendar, not from future price data. Use NYSE holiday rules, including Juneteenth from 2022. Unscheduled closures (2018-12-05, 2025-01-09) need not be anticipated before they were announced.
- A wait is cleared by a stop, an exit, a reversal or the end of the day.

Scheduled FOMC statement dates (the unscheduled March 2020 actions are excluded, and the cancelled 2020-03-18 meeting is not used):
2017: 02-01, 03-15, 05-03, 06-14, 07-26, 09-20, 11-01, 12-13
2018: 01-31, 03-21, 05-02, 06-13, 08-01, 09-26, 11-08, 12-19
2019: 01-30, 03-20, 05-01, 06-19, 07-31, 09-18, 10-30, 12-11
2020: 01-29, 04-29, 06-10, 07-29, 09-16, 11-05, 12-16
2021: 01-27, 03-17, 04-28, 06-16, 07-28, 09-22, 11-03, 12-15
2022: 01-26, 03-16, 05-04, 06-15, 07-27, 09-21, 11-02, 12-14
2023: 02-01, 03-22, 05-03, 06-14, 07-26, 09-20, 11-01, 12-13
2024: 01-31, 03-20, 05-01, 06-12, 07-31, 09-18, 11-07, 12-18
2025: 01-29, 03-19, 05-07, 06-18, 07-30, 09-17, 10-29, 12-10
2026: 01-28, 03-18, 04-29, 06-17, 07-29, 09-16, 10-28, 12-09
2027: 01-27, 03-17, 04-28, 06-09, 07-28, 09-15, 10-27, 12-08

CPI release dates (MM-DD):
2017: 10-13, 11-15, 12-13
2018: 01-12, 02-14, 03-13, 04-11, 05-10, 06-12, 07-12, 08-10, 09-13, 10-11, 11-14, 12-12
2019: 01-11, 02-13, 03-12, 04-10, 05-10, 06-12, 07-11, 08-13, 09-12, 10-10, 11-13, 12-11
2020: 01-14, 02-13, 03-11, 04-10, 05-12, 06-10, 07-14, 08-12, 09-11, 10-13, 11-12, 12-10
2021: 01-13, 02-10, 03-10, 04-13, 05-12, 06-10, 07-13, 08-11, 09-14, 10-13, 11-10, 12-10
2022: 01-12, 02-10, 03-10, 04-12, 05-11, 06-10, 07-13, 08-10, 09-13, 10-13, 11-10, 12-13
2023: 01-12, 02-14, 03-14, 04-12, 05-10, 06-13, 07-12, 08-10, 09-13, 10-12, 11-14, 12-12
2024: 01-11, 02-13, 03-12, 04-10, 05-15, 06-12, 07-11, 08-14, 09-11, 10-10, 11-13, 12-11
2025: 01-15, 02-12, 03-12, 04-10, 05-13, 06-11, 07-15, 08-12, 09-11, 10-24, 12-18
2026: 01-13, 02-13, 03-11, 04-10, 05-12, 06-10, 07-14, 08-12, 09-11, 10-14, 11-10, 12-10

Nonfarm payroll release dates (MM-DD):
2017: 10-06, 11-03, 12-08
2018: 01-05, 02-02, 03-09, 04-06, 05-04, 06-01, 07-06, 08-03, 09-07, 10-05, 11-02, 12-07
2019: 01-04, 02-01, 03-08, 04-05, 05-03, 06-07, 07-05, 08-02, 09-06, 10-04, 11-01, 12-06
2020: 01-10, 02-07, 03-06, 04-03, 05-08, 06-05, 07-02, 08-07, 09-04, 10-02, 11-06, 12-04
2021: 01-08, 02-05, 03-05, 04-02, 05-07, 06-04, 07-02, 08-06, 09-03, 10-08, 11-05, 12-03
2022: 01-07, 02-04, 03-04, 04-01, 05-06, 06-03, 07-08, 08-05, 09-02, 10-07, 11-04, 12-02
2023: 01-06, 02-03, 03-10, 04-07, 05-05, 06-02, 07-07, 08-04, 09-01, 10-06, 11-03, 12-08
2024: 01-05, 02-02, 03-08, 04-05, 05-03, 06-07, 07-05, 08-02, 09-06, 10-04, 11-01, 12-06
2025: 01-10, 02-07, 03-07, 04-04, 05-02, 06-06, 07-03, 08-01, 09-05, 11-20, 12-16
2026: 01-09, 02-11, 03-06, 04-03, 05-08, 06-05, 07-02, 08-07, 09-04, 10-02, 11-06, 12-04

Dates that are not NYSE sessions are simply ignored.

Unit checks from the paper:
- sigma = 0.5%, R = 0.5, T = G = F = 1, D = V = 0.5 gives L0 = 2 and L = 1.
- sigma = 1%, R = 0.5, p = 0.70, D = 0.5, G = 1.5, V = 0.5 gives L = 0.825.
- 24 shares at 500 gives a one-way fee of 2.324 and k = 0.04273%.
- a = 0.80%, b = 0.64% gives h = 2 and an RSI weight of 1.25.

## Validation
- Code attempts: 1 (passed on the first try: no)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review intraday-breakout-overnight-qqq-nozaki-2026 --match yes` (or `--match no --note "..."`)
