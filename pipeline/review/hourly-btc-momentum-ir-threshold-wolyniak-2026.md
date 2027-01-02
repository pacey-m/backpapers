# Hourly Bitcoin Momentum with Information-Ratio Threshold Selection (`hourly-btc-momentum-ir-threshold-wolyniak-2026`)

- Outcome: **published** on 2027-01-02 (AI-generated, unverified)
- Paper: From Forecast Error to Trading Outcomes: A Chronological Decision-Layer Evaluation of Frozen Models in Hourly Bitcoin (Jan Wołyniak, Robert Ślepaczuk, 2026). https://arxiv.org/abs/2612.03609
- Found by: arxiv (`arxiv:2612.03609#hourly-btc-momentum-with-adaptive-threshold`); text used: full text (https://arxiv.org/html/2612.03609), read in memory, references and proofs removed (5,740 characters)
- One of several strategies in this paper: Hourly BTC momentum with adaptive threshold: Same as the reversal rule, but follow the sign of the last hourly Bitcoin return when its size exceeds the threshold. The threshold is chosen by the trailing one-year information ratio, with cash as the default.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper defines this hourly momentum rule as one of its active controls, trades it through the same threshold selector as the models and reports its results (a net loss). It needs only hourly BTC/USD prices, which the intraday crypto engine has.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: -0.55, annual return: -0.063, annual vol: 0.1069
- Where: Momentum control, 2018 to July 2025, net of 10 bp per exposure unit. Sharpe from Table B.2 (zero cash rate), annual compounded return from Table 5, annualised standard deviation from Table B.1.

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 3.1); our own choice: Decisions at the hour boundary with a one-minute fill on Coinbase data
- Rule 2: found in the paper (Section 3.5)
- Rule 3: found in the paper (Section 3.5, with Equation 2 in Section 3.2)
- Rule 4: found in the paper (Section 3.3)
- Rule 5: found in the paper (Section 3.1); our own choice: An hourly bar counts as present without requiring all 60 minute records
- Rule 6: found in the paper (Section 3.3); our own choice: Execution prices taken as hourly bar opens; one continuous history from 2017
- Rule 7: found in the paper (Section 3.3)
- Rule 8: found in the paper (Section 3.3, Equations 5-7)
- Rule 9: found in the paper (Section 3.3)
- Rule 10: found in the paper (Section 3.3)
- Rule 11: found in the paper (Section 3.2)

## Notes from extraction to coding
Use decision times "01:00" through "23:00" plus "close", with 60-minute bars. Request enough history for 8,760 scored rows plus the 512-bar filter and a few extra rows (about 9,300 hourly bars). Bars before 1 January 2017 are used only to satisfy the 512-bar filter.

Index the rows by available bars. Row s has signal close[s]/close[s-1]-1 and return open[s+2]/open[s+1]-1, where s+1 and s+2 are the next available bars. At a decision after bar b, the last scored row is b-2, whose return ends at the open of bar b. If hours are missing, the row's return simply spans the gap and the position is retained over it.

For the switching charge of the first row in the window, use the candidate position of the row just before it (0 if there is none).

Compute all 21 candidates as one vectorised (rows x 21) array. Compute the ARC exponent from the sum of log1p(R). A candidate with no trades in the window has zero standard deviation and is not eligible. Treat standard deviations below about 1e-15 as zero.

Return an explicit target weight (+1, -1 or 0) at every decision. The position is expected to be nonzero in only a very small share of hours (about 0.1% in the paper).

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review hourly-btc-momentum-ir-threshold-wolyniak-2026 --match yes` (or `--match no --note "..."`)
