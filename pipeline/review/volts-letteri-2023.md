# VolTS: Lead-Stock Trend Signals from Volatility Clusters and Granger Causality (`volts-letteri-2023`)

- Outcome: **published** on 2027-01-02 (AI-generated, unverified)
- Paper: VolTS: A Volatility-based Trading System to forecast Stock Markets Trend using Statistics and Machine Learning (Ivan Letteri, 2023). https://arxiv.org/abs/2307.13422
- Found by: arxiv (`arxiv:2307.13422`); text used: full text (https://arxiv.org/html/2307.13422), read in memory, references and proofs removed (6,918 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper states and backtests a trading rule on US stocks: the moving-average trend of a predictor stock, found by Granger tests, sets the position in a target stock, and daily closes are enough to compute it. The moving-average window is never given, so the copy is a loose one.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 3.3, discussion of Fig. 6; Table 2); our own choice: Holding the pairs fixed over the whole backtest and giving each one third of NAV, reset at signal changes
- Rule 2: found in the paper (Section 4, Results and Discussion); our own choice: Simple moving average with a 5-session window
- Rule 3: found in the paper (Section 2.3, Trend Following strategy)
- Rule 4: found in the paper (Abstract); our own choice: Netting the two QCOM pair positions into one weight
- Rule 5: found in the paper (Abstract); our own choice: Daily check at the close, with orders sent only when a signal changes

## Notes from extraction to coding
Universe: AMZN, META, MU, QCOM (META is the former FB; Yahoo's META series has the full history). The signal for each leader is close_t >= mean(close_{t-4..t}); a tie counts as long. Compute today's three signals and the previous session's three signals from the price history. Return 'no change' if they are identical and positions have already been set. The META weight is never zero once set, so an empty portfolio identifies the first decision. If any leader has fewer than 5 closes (or 6 for the comparison with the previous session), hold nothing, or just set the weights on the first valid day. QCOM's net weight may be exactly 0 when the META and MU signals disagree. Gross exposure is at most 1.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review volts-letteri-2023 --match yes` (or `--match no --note "..."`)
