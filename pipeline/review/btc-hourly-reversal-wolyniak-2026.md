# Hourly Bitcoin Reversal with Information-Ratio Threshold Selection (`btc-hourly-reversal-wolyniak-2026`)

- Outcome: **published** on 2027-01-02 (AI-generated, unverified)
- Paper: From Forecast Error to Trading Outcomes: A Chronological Decision-Layer Evaluation of Frozen Models in Hourly Bitcoin (Jan Wołyniak, Robert Ślepaczuk, 2026). https://arxiv.org/abs/2612.03609
- Found by: arxiv (`arxiv:2612.03609#hourly-btc-reversal-with-adaptive-threshold`); text used: full text (https://arxiv.org/html/2612.03609), read in memory, references and proofs removed (5,740 characters)
- One of several strategies in this paper: Hourly BTC reversal with adaptive threshold: Each hour, take a position opposite to the sign of the last hourly Bitcoin return when its size exceeds a threshold, otherwise stay flat. The threshold comes from the same 21-value grid and is chosen by the trailing one-year information ratio of each threshold's account, with cash as the default; trades execute at the next minute's open at 10 bp per unit of exposure change.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper defines and tests this rule as its reversal control: the negative of the last hourly return, run through the same 21-threshold, trailing information-ratio selector as the models, with returns, risk and turnover reported. Hourly BTC-USD bars with a one-minute fill delay are enough to rebuild it.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: -0.05, annual return: -0.0055, annual vol: 0.0686
- Where: Reversal control, 2018-2025, one-minute delayed fills, 10 bp per unit of exposure change. Sharpe (zero cash rate) from Table B.2; annual compounded return from Table 5; annualised standard deviation from Table B.1. The paper also reports a compounded-return information ratio of -0.08 and a cumulative return of -4.06%.

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 3.2); our own choice: BTC-USD from Coinbase; the midnight fill is at the next day's open
- Rule 2: found in the paper (Section 3.5)
- Rule 3: found in the paper (Section 3.3)
- Rule 4: found in the paper (Section 3.1); our own choice: Presence of hourly bars replaces the 60-minute-record check; ineligible hours are flat
- Rule 5: found in the paper (Section 3.3 and Equation 4); our own choice: Accounts marked at hourly closes
- Rule 6: found in the paper (Section 3.3)
- Rule 7: found in the paper (Section 3.3, Equations 5-7)
- Rule 8: found in the paper (Section 3.3, after Equation 8)
- Rule 9: found in the paper (Section 3.2)

## Notes from extraction to coding
Decision times are "01:00" through "23:00" plus "close" (24:00 UTC), with 60-minute bars.

History needed for a full window is about 8,760 + 512 + 3 hourly bars. If less is available, use what there is; the 24-row minimum still applies. Do not delay the start to wait for a full window.

Candidate positions depend only on prices and eligibility, so all 21 histories can be rebuilt vectorised from the bar history at each call (or updated incrementally).

Rows begin at the first bar that has 512 bars of context. Earlier hours are not rows. Later ineligible hours are rows with p = 0, and they still pay the 0.001 charge if the candidate was holding a position.

For p_{s-1} on the first row of the window, use the candidate's actual previous position, not 0.

A missing bar must be detected from timestamps (or from NaN if the engine supplies a full hourly grid). Do not forward-fill it. A return across a gap in a held position is the full price change to the next available bar.

Compute ARC as expm1(Y * mean(log1p(R))). Reject non-finite scores, including overflow. Treat scores within 1e-12 relative difference as tied (our choice). Treat a standard deviation of exactly zero (all rows identical) as ineligible.

Return "no change" when the new target equals the current position, so that a held position is not rebalanced for drift.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review btc-hourly-reversal-wolyniak-2026 --match yes` (or `--match no --note "..."`)
