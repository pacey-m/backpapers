# Hourly Bitcoin Momentum with Information-Ratio Threshold Selection (`btc-hourly-momentum-ir-wolyniak-2026`)

- Outcome: **failed** on 2027-01-01 (AI-generated, unverified)
- Paper: From Forecast Error to Trading Outcomes: A Chronological Decision-Layer Evaluation of Frozen Models in Hourly Bitcoin (Jan Wołyniak, Robert Ślepaczuk, 2026). https://arxiv.org/abs/2612.03609
- Found by: arxiv (`arxiv:2612.03609#hourly-btc-momentum-with-adaptive-threshold`); text used: full text (https://arxiv.org/html/2612.03609), read in memory, references and proofs removed (5,740 characters)
- One of several strategies in this paper: Hourly BTC momentum with adaptive threshold: Same as the reversal rule, but follow the sign of the last hourly Bitcoin return when its size exceeds the threshold. The threshold is chosen by the trailing one-year information ratio, with cash as the default.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper states an hourly momentum control (follow the last hourly return through the same adaptive IR* threshold selector) and reports its return, risk and turnover over 2018-2025. It can be rebuilt in full from hourly and minute Bitcoin prices, using Coinbase in place of Bitstamp.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: -0.55, annual return: -0.063, annual vol: 0.1069
- Where: Momentum control, 2018 to July 2025, 10 bp per exposure unit, one-minute delay: Sharpe from Table B.2 (zero-return cash), annualised compounded return from Table 5 (ARC), volatility from Table B.1 (ASD).

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 3.2); our own choice: Coinbase hourly bars in place of the Bitstamp archive
- Rule 2: found in the paper (Section 3.5)
- Rule 3: found in the paper (Section 3.2)
- Rule 4: found in the paper (Section 3.1); our own choice: Minute-count check dropped; ineligible hours set to zero exposure
- Rule 5: found in the paper (Section 3.3)
- Rule 6: found in the paper (Section 3.3); our own choice: Hourly bar open used as the price mark
- Rule 7: found in the paper (Section 3.3)
- Rule 8: found in the paper (Section 3.3)
- Rule 9: found in the paper (Section 3.3)
- Rule 10: found in the paper (Section 3.5)

## Notes from extraction to coding
- Use rebalance I with 60-minute bars and decision times "01:00" to "23:00" plus "close" (24:00 UTC).
- Request enough history for 8,760 scoring rows plus the 512-bar eligibility context and a few extra bars (about 390 days).
- Check how the engine labels bars (start or end time). Bar b is the bar that has just completed. Q_s is the open of bar s+1, so the newest usable row s = b-2 needs Q_(b-1), the open of bar b.
- Reindex the bars to a full hourly grid to detect missing hours. A row's signal e_s needs bars s and s-1. A return whose Q is missing should span to the next available open, with the exposure carried across the gap.
- Before a full year of rows is available, use what exists (minimum 24).
- The 0.001 charge is only part of the band-scoring signal. It is separate from the engine's own trading costs.
- p_(s-1) for the first row in the window is the exposure of the preceding row (compute it from the data). It is 0 only if no preceding row exists.
- Precompute the signals as a 21-column array and vectorise, since the function runs about 24 times a day.
- A band that never traded has zero volatility and cannot be chosen.
- Always return an explicit target weight, including 0.

## Validation
- Code attempts: 2 (passed on the first try: no)
- Attempt 1 failed: data_coverage: lookback 9360 60Min bars needs 8616 more bars before 2017-12-01 (intraday data starts 2017-12-01)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review btc-hourly-momentum-ir-wolyniak-2026 --match yes` (or `--match no --note "..."`)
