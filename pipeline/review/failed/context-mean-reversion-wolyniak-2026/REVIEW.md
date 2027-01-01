# Bitcoin Context-Mean Reversion with Information-Ratio Threshold Selection (`context-mean-reversion-wolyniak-2026`)

- Outcome: **failed** on 2027-01-01 (AI-generated, unverified)
- Paper: From Forecast Error to Trading Outcomes: A Chronological Decision-Layer Evaluation of Frozen Models in Hourly Bitcoin (Jan Wołyniak, Robert Ślepaczuk, 2026). https://arxiv.org/abs/2612.03609
- Found by: arxiv (`arxiv:2612.03609#hourly-btc-context-mean-reversion-with-adaptive-threshold`); text used: full text (https://arxiv.org/html/2612.03609), read in memory, references and proofs removed (5,740 characters)
- One of several strategies in this paper: Hourly BTC context-mean reversion with adaptive threshold: Each hour, take a position in the direction of the 512-hour mean close relative to the current close (long when the mean is above the close, short when below) when the gap exceeds a threshold, otherwise stay flat. The threshold is chosen by the trailing one-year information ratio, with cash as the default.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper defines the context-mean signal as one of its active controls, trades it with the same long-short-flat threshold selector as the models, and reports its net results. The full rule can be computed from hourly Bitcoin prices.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: -0.46, annual return: -0.1243, annual vol: 0.2321
- Where: Context mean control, 2018 to July 2025, net of 10 bp per exposure unit: Sharpe from Table B.2, annualised compounded return from Table 5, annualised volatility (ASD) from Table B.1.

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 3.2)
- Rule 2: found in the paper (Section 3.5)
- Rule 3: found in the paper (Section 3.3)
- Rule 4: found in the paper (Section 3.1); our own choice: Treating an hour as complete when its bar exists, instead of counting 60 minute records.
- Rule 5: found in the paper (Section 3.3); our own choice: Hourly closes used as the execution prices in the candidate returns.
- Rule 6: found in the paper (Section 3.3)
- Rule 7: found in the paper (Section 3.3)
- Rule 8: found in the paper (Section 3.3)
- Rule 9: found in the paper (Section 3.2); our own choice: Returning no change when the target equals the current position.

## Notes from extraction to coding
Bands in fractions are the percent values divided by 100 (0.00125 ... 0.30).

History needed is about 8,760 + 512 + 2 hourly bars (roughly 390 days). Compute the rolling 512-bar mean and the candidate positions over the whole visible history in a vectorised way (21 bands).

Place the bars on a full hourly UTC grid to detect gaps. A row is eligible only when all 512 grid hours ending at it are present. For a missing hour, keep the hypothetical position's price change by computing r_s to the next available close.

Rows before the first complete 512-bar window are not part of the history. Eligible-history rows with a flat position count as zero returns (apart from exit charges).

The first candidate row has p_(s-1) = 0. If the window is cut from a longer path, take p_(s-1) from the actual previous row.

Treat a standard deviation of zero as a disqualified band. Compare scores with a small tolerance (for example 1e-12) for ties. The selected band may change each hour; the live position follows the newly selected band's signal.

## Validation
- Code attempts: 2 (passed on the first try: no)
- Attempt 1 failed: data_coverage: lookback 9275 60Min bars needs 8531 more bars before 2017-12-01 (intraday data starts 2017-12-01)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review context-mean-reversion-wolyniak-2026 --match yes` (or `--match no --note "..."`)
