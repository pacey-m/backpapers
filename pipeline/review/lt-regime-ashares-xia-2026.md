# Bull and Bear Regime Switching in Chinese A-Shares (20% Lunde-Timmermann Filter) (`lt-regime-ashares-xia-2026`)

- Outcome: **published** on 2027-01-02 (AI-generated, unverified)
- Paper: Systematic identification of bear and bull markets for trading strategy design (Yifan Xia, 2026). https://doi.org/10.54254/3049-5768/2026.39743
- Found by: openalex (`doi:10.54254/3049-5768/2026.39743`); text used: full text (https://jfba.ewapub.com/article/view/39743.pdf), read in memory, references and proofs removed (1,759 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper tests a regime-switching rule on the SSE Composite whose signal can be computed from Yahoo's index series, and a US-listed A-share ETF can stand in for the index. The headline version holds Chinese active mutual funds, which we do not have, so a copy of it would be loose; the index version (Table 8) is described and the fund version is listed separately.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: 1.18, annual return: None, annual vol: None
- Where: Table 8, p. 107: regime-switching rule on the SSE Composite with bull and bear thresholds of 0.20 and 0.20. Annualised, gross of costs, and the highest cell of a grid search; the sample window of the grid is not stated.

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 4.6, p. 107); our own choice: Starting the history in 2015 (data limit).
- Rule 2: our own choice: Starting state and starting peak.
- Rule 3: found in the paper (Section 4.1.1, p. 102); our own choice: Restarting the trough at the switch.
- Rule 4: found in the paper (Section 5.1, p. 108); our own choice: Restarting the peak at the switch.
- Rule 5: found in the paper (Section 4.6.4, p. 108); our own choice: ASHR as the traded instrument; cash in bear phases is carried over from Section 5.
- Rule 6: found in the paper (Section 5.1, p. 108); our own choice: Trading at the next session's close.

## What a second reading of the paper found
Sent back for correction before the code was written.

- Rules use a 20% bear threshold from Table 8's calibration grid. Section 5's main strategy selects bull 20%, bear 25% on 2016–2022, then tests out of sample; it is computable from the index. Use those, replacing only the funds with ASHR. Record that Tables 9–10 instead place 0.47/0.80 at λ1=0.25, λ2=0.20. (the paper: "The (0.20, 0.25) pair maximizes the Sharpe ratio in the training sample.")

## Notes from extraction to coding
Universe is ASHR and 000001.SS; the weight of 000001.SS is always 0. On each call, drop NaNs from the 000001.SS series and run the state machine in one pass from its first value to the decision date. Use strict inequalities (close < 0.80*peak, close > 1.20*trough). Update the extremum with the current close before testing the threshold. Repeated (forward-filled) values do not change the result. Return ASHR 1.0 in the bull state and 0.0 in the bear state. The first backtest decision takes whatever state the history since 2015 implies.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review lt-regime-ashares-xia-2026 --match yes` (or `--match no --note "..."`)
