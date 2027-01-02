# Hourly Bitcoin Context-Mean Reversion with Information-Ratio Threshold Selection (`context-mean-reversion-wolyniak-2026`)

- Outcome: **published** on 2027-01-02 (AI-generated, unverified)
- Paper: From Forecast Error to Trading Outcomes: A Chronological Decision-Layer Evaluation of Frozen Models in Hourly Bitcoin (Jan Wołyniak, Robert Ślepaczuk, 2026). https://arxiv.org/abs/2612.03609
- Found by: arxiv (`arxiv:2612.03609#hourly-btc-context-mean-reversion-with-adaptive-threshold`); text used: full text (https://arxiv.org/html/2612.03609), read in memory, references and proofs removed (5,740 characters)
- One of several strategies in this paper: Hourly BTC context-mean reversion with adaptive threshold: Each hour, take a position in the direction of the 512-hour mean close relative to the current close (long when the mean is above the close, short when below) when the gap exceeds a threshold, otherwise stay flat. The threshold is chosen by the trailing one-year information ratio, with cash as the default.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper states the context-mean signal as one of its active controls, trades it through the same hourly threshold selector as its other signals, and reports its results. It needs only hourly BTC/USD prices, which the intraday crypto option covers.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: -0.46, annual return: -0.1243, annual vol: 0.2321
- Where: Context-mean control, 2018 to July 2025, one-minute delayed execution, 10 bp per unit of exposure change. Sharpe (zero cash rate) from Table B.2; annualised compounded return from Table 5; annualised standard deviation from Table B.1. The paper's own IR* for this path is -0.54 (Table B.1).

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 3.2)
- Rule 2: found in the paper (Section 3.5); our own choice: Simple arithmetic mean including the current close, expressed as mean over close minus one.
- Rule 3: found in the paper (Section 3.1); our own choice: Flat while ineligible; the 60-minute-records condition is not checked.
- Rule 4: found in the paper (Section 3.3)
- Rule 5: found in the paper (Section 3.3); our own choice: Returns measured between hourly closes instead of the one-minute-delayed opens.
- Rule 6: found in the paper (Section 3.3)
- Rule 7: found in the paper (Section 3.3)
- Rule 8: found in the paper (Section 3.3)
- Rule 9: found in the paper (Section 3.2); our own choice: No re-sizing trade while the position's direction is unchanged.

## Notes from extraction to coding
Use decision times "01:00" to "23:00" plus "close" with 60-minute bars. The history needed is about 512 + 8,760 + 2 hourly bars; before that, use the rows available (cash if under 24).

Rows exist only from the first bar that has 512 bars of history. Each threshold account is one continuous path: the |p_s - p_(s-1)| charge for the first row inside a rolling window uses the position of the row just before it, and only the very first row ever uses 0.

Alignment: at the decision after bar b, the last scored row is s = b-2, with r_s = P_(b-1) / P_(b-2) - 1. The live position uses e_b with the threshold chosen from rows up to b-2.

A bar is consecutive when its timestamp is exactly one hour after the previous one. If a bar is missing, the next row's return spans the whole gap from the last available close.

Vectorise over the 21 thresholds, or keep running sums of ln(1+R), R and R squared, because there are about 24 decisions a day over many years. Any cache must give the same result as recomputing from the history passed in.

A threshold that never traded in the window has zero volatility and zero growth, so it is not eligible. Treat scores within about 1e-12 as tied and take the larger threshold.

When the target equals the sign of the current position, return no change so that a short position is not re-sized every hour. Annual configuration selection from the paper does not apply to this control.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review context-mean-reversion-wolyniak-2026 --match yes` (or `--match no --note "..."`)
