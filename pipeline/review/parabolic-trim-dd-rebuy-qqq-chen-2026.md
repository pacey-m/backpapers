# Parabolic-Spike Gain Trim with Staged Drawdown Re-entry (Taiwan Equities) (`parabolic-trim-dd-rebuy-qqq-chen-2026`)

- Outcome: **published** on 2027-01-02 (AI-generated, unverified)
- Paper: Decoupling Take-Profit, Reset Rules, and Reinvestment Anchors in Long-Horizon ETF Dollar-Cost Averaging (Cheng-An Chen, 2026). https://doi.org/10.5281/zenodo.25409579
- Found by: openalex (`doi:10.5281/zenodo.25409579`); text used: full text (https://zenodo.org/records/25409580/files/Decoupling%20Take-Profit,%20Reset%20Rules,%20and%20Reinvestment%20Anchors%20in%20Long-Horizon%20ETF%20Dollar-Cost%20Averaging.pdf), read in memory, references and proofs removed (1,469 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper states and tests a daily price rule (trim gains after a spike above the 20-day average, rebuy in stages on drawdowns from the one-year high) that daily closes can reproduce. It tests this rule only on 0050.TW, for which EWT is a close but not identical US-listed stand-in.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: 0.962, annual return: None, annual vol: None
- Where: Table 7 (Study 2D out-of-sample test, 2017-2026), row Classic (+10% / -15/-25/-35) on 0050.TW, p. 9; pure DCA 0.948 in the same table, risk-free rate 1.5%. XIRR there is 23.96% (money-weighted, so not entered as annual return). Full 2007-2026 Sharpe for the same rule is 0.539 (Table 5).

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 3.2, Track 1 (Base DCA), p. 4); our own choice: Starting the account in 2015 and using a unit contribution.
- Rule 2: found in the paper (Section 3.3, Study 1 definitions, p. 5); our own choice: Handling of the warm-up period and the order of operations within a day.
- Rule 3: found in the paper (Section 3.3, Study 2, p. 5)
- Rule 4: found in the paper (Section 3.3, Study 2, p. 5); our own choice: Using the highest unfired tier reached, marking lower tiers, and one sale per day.
- Rule 5: found in the paper (Section 3.3, Study 2, equation (4), p. 5); our own choice: Proportional cost-basis reduction and ignoring a zero-size sale.
- Rule 6: found in the paper (Section 2.3, p. 3); our own choice: Separate timers for each side and the limit of one sale and one buy-back per month.
- Rule 7: found in the paper (Table 5 note, p. 8); our own choice: No buy-back on a sale day.
- Rule 8: found in the paper (Section 3.2, Track 1 (Base DCA), p. 4); our own choice: Translating the account into a target weight, treating the empty account as fully invested, and sending targets only on event days.

## What a second reading of the paper found
Sent back for correction before the code was written.

- Rule 7 sends targets only on the first decision, trades, or contributions while holding cash. If the first decision precedes the first contribution (N=C=0), later contributions send nothing, leaving EWT unbought until a sale. The paper invests every contribution; also send the target on the first contribution, treating the empty account as fully invested. (the paper: "a fixed D = NT$10,000 is invested on the scheduled deduction day")

## Notes from extraction to coding
Use all history from 2015 on every call (expanding window) and replay the simulated account day by day from the first close, so the function is deterministic and stateless. The contribution day is the first session, per calendar month, with day of month >= 15. Count cooldowns in sessions: allowed if current index - last trade index >= 21. The first sale and first buy-back have no prior timer. Use a small tolerance for C > 0. The simulated account ignores trading costs and cash interest. While N = 0 and C = 0 the target weight is 1.0 (do not divide by zero). The day of the first contribution must send a target (1.0) even though C = 0, so EWT is bought even if an earlier decision did not lead to a position. Evaluate the tier fraction, cost basis and cap with values after that day's contribution. On non-event days return no change, so the engine's weight drifts with the price just as the simulated account's does.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review parabolic-trim-dd-rebuy-qqq-chen-2026 --match yes` (or `--match no --note "..."`)
