# Hourly Bitcoin Reversal with Information-Ratio Threshold Selection (`btc-hourly-reversal-wolyniak-2026`)

- Outcome: **failed** on 2027-01-01 (AI-generated, unverified)
- Paper: From Forecast Error to Trading Outcomes: A Chronological Decision-Layer Evaluation of Frozen Models in Hourly Bitcoin (Jan Wołyniak, Robert Ślepaczuk, 2026). https://arxiv.org/abs/2612.03609
- Found by: arxiv (`arxiv:2612.03609#hourly-btc-reversal-with-adaptive-threshold`); text used: full text (https://arxiv.org/html/2612.03609), read in memory, references and proofs removed (5,740 characters)
- One of several strategies in this paper: Hourly BTC reversal with adaptive threshold: Each hour, take a position opposite to the sign of the last hourly Bitcoin return when its size exceeds a threshold, otherwise stay flat. The threshold comes from the same 21-value grid and is chosen by the trailing one-year information ratio of each threshold's account, with cash as the default; trades execute at the next minute's open at 10 bp per unit of exposure change.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper defines an hourly reversal control (the negative of the last hourly Bitcoin return, with the 21-threshold information-ratio selector and cash option) and reports its net result. It can be rebuilt in full from hourly and minute BTC-USD prices.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: -0.05, annual return: -0.0055, annual vol: 0.0686
- Where: Reversal control, 2018 to July 2025, net of 10 bp per exposure unit. Sharpe (zero-return cash) from Table B.2; annual compounded return from Table 5; annualised volatility from Table B.1.

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 3.2)
- Rule 2: found in the paper (Section 3.5)
- Rule 3: found in the paper (Section 3.3)
- Rule 4: found in the paper (Section 3.1); our own choice: Checking only that hourly bars are present, not that each has 60 minute records.
- Rule 5: found in the paper (Section 3.3); our own choice: Using the next hourly bar's open as the execution price in the score.
- Rule 6: found in the paper (Section 3.3)
- Rule 7: found in the paper (Section 3.3)
- Rule 8: found in the paper (Section 3.3)
- Rule 9: found in the paper (Section 1, Introduction)

## Notes from extraction to coding
Use 60-minute bars with decision times "01:00" through "23:00" plus "close" (24:00 UTC).

The history window must cover at least 8,762 hourly bars, plus 512 more for the eligibility check of the oldest rows (about 390 days). If the engine supplies less, say so rather than silently shortening the 8,760-row window.

Bar timestamps: check how the engine labels them (start or end). Row s uses signal e_s from the closes of bars s and s-1, Q_s = open of bar s+1 and Q_(s+1) = open of bar s+2. The last scored row, s = b-2, therefore uses the opens of bars b-1 and b.

Compute everything vectorised: a 21-column position matrix over the window, then returns and scores. p_(s-1) for the first row in the window comes from the preceding bar, not from an assumed flat position, except at the start of the 2017 history.

If an hourly bar is missing, the signal is 0 until 512 consecutive bars exist again. A threshold account with no trades has zero volatility and cannot be chosen.

When the target sign equals the currently held position, return "no change" so that weight drift does not cause small trades. The paper charges only changes in the -1/0/+1 exposure.

## Validation
- Code attempts: 2 (passed on the first try: no)
- Attempt 1 failed: data_coverage: lookback 9300 60Min bars needs 8556 more bars before 2017-12-01 (intraday data starts 2017-12-01)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review btc-hourly-reversal-wolyniak-2026 --match yes` (or `--match no --note "..."`)
