# Pairs Trading Sector ETFs Against Their Industry ETFs (`sector-industry-pairs-verma-2026`)

- Outcome: **published** on 2027-01-01 (AI-generated, unverified)
- Paper: The Cost of Waiting When Mean Reversion Fails to Pay What Investors Capture after Execution and Costs (Ajay Kumar Verma, Shravya Barkam, 2026). https://arxiv.org/abs/2612.49486
- Found by: arxiv (`arxiv:2612.49486`); text used: full text (https://arxiv.org/html/2612.49486), read in memory, references and proofs removed (5,041 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper defines a complete daily pairs-trading rule on 11 sector and industry SPDR ETF pairs, all with long daily price histories, so its main portfolio can be tested directly.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: -0.35, annual return: -0.009, annual vol: 0.025
- Where: Table 8, column 'Full size' (also Table A5, portfolio without signals): equal-weight portfolio of the eleven test pairs after costs of 10 basis points per dollar traded, July 2008 to December 2026.

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 3.1 and Table A1)
- Rule 2: found in the paper (Table 8 note, Section 7.3)
- Rule 3: found in the paper (Section 3.3); our own choice: The 440-return estimation length
- Rule 4: found in the paper (Section 3.3, below Equation (2)); our own choice: Sample standard deviation
- Rule 5: found in the paper (Section 3.3); our own choice: Entry on any day beyond the threshold while flat
- Rule 6: found in the paper (Section 3.3)
- Rule 7: found in the paper (Section 3.3); our own choice: No reopening on the exit day
- Rule 8: found in the paper (Table 2, Updates)

## Notes from extraction to coding
The function can be stateless. On each decision date, replay every pair's state day by day from the first session of the current calendar year, starting flat, with that year's h. This works because all positions are closed at year end. Compare the state after today with the state after the previous session: if no pair changed, return 'no change'; otherwise return the full netted target vector. The first decision of a year should also return targets (all zero if nothing is open).

For h, take the sessions dated before 1 January of year Y and use the last 440 daily returns among them. If fewer are available, use what there is. The 60-session window at the start of January reaches into the prior year; compute it with the new h.

Year end: the last session of year Y is the last weekday on or before 31 December. The flattening decision date is the weekday before it, so every decision date on or after that day has zero targets. Derive this from the date alone, without looking ahead in the data.

Signs: for z > +2, weight I = +(1/(1+h))/11 and S = -(h/(1+h))/11. For z < -2, reverse both. If a pair has missing prices or h <= 0, keep it flat. Gross exposure is at most 1.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review sector-industry-pairs-verma-2026 --match yes` (or `--match no --note "..."`)
