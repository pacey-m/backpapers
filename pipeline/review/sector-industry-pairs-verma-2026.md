# Pairs Trading Sector ETFs Against Their Industry ETFs (`sector-industry-pairs-verma-2026`)

- Outcome: **published** on 2027-01-02 (AI-generated, unverified)
- Paper: The Cost of Waiting When Mean Reversion Fails to Pay What Investors Capture after Execution and Costs (Ajay Kumar Verma, Shravya Barkam, 2026). https://arxiv.org/abs/2612.49486
- Found by: arxiv (`arxiv:2612.49486`); text used: full text (https://arxiv.org/html/2612.49486), read in memory, references and proofs removed (5,041 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper fully states a daily pairs rule and reports the portfolio of its eleven sector/industry ETF pairs after costs. All the funds are available as adjusted daily closes, and next-close execution matches the engine.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: -0.35, annual return: -0.009, annual vol: 0.025
- Where: Table 8, column 'Full size' (matches Table A5, Portfolio without stress signals): equal-weight portfolio of the eleven test pairs, July 2008 to December 2026, after costs of 10 basis points per dollar traded, cash earning no interest.

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 3.1)
- Rule 2: found in the paper (Section 3.3); our own choice: Simple returns and a regression with intercept.
- Rule 3: found in the paper (Section 3.3, Equation (2)); our own choice: Sample standard deviation.
- Rule 4: found in the paper (Section 3.3); our own choice: Entry on the level of the score, without requiring a fresh crossing.
- Rule 5: found in the paper (Section 3.3); our own choice: Reversal on the same session if the opposite threshold is passed.
- Rule 6: found in the paper (Table 2, row Updates); our own choice: Timing of the closing order, and no new positions from the last two sessions.
- Rule 7: found in the paper (Table 8, note); our own choice: Netting of shared funds and resetting weights only when a pair changes.

## Notes from extraction to coding
Make the function stateless. Because everything is closed at year end, each pair's state on date t can be rebuilt by replaying the rules from the first session of t's calendar year through t, using that year's h. The history before that year is used only for h and for the 60-session window.

Do not infer pair states from current weights, since XLF, XLV and XLY are shared between pairs and their weights are netted.

h uses the returns dated within calendar years Y-2 and Y-1. For 2018 these are 2016 and 2017. Skip a pair for a year if h cannot be estimated or is not positive (not expected).

The last NYSE session of a year is the last weekday on or before 31 December. The second-to-last is the weekday before it. On both, every pair's target state is flat.

Process each session in this order: (1) if in a position and the exit condition holds, set the pair flat; (2) if flat, apply the entry test. Do not test for an exit on the signal day itself. An exit signal may occur on the session when the entry order fills.

Return the full weight vector (all 17 tickers, netted across pairs) when any pair's state differs from its state on the previous session, or when targets are non-zero but nothing is held. Otherwise return 'no change'. Gross exposure never exceeds 1.

If a price is missing on a date, keep that pair's state unchanged.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review sector-industry-pairs-verma-2026 --match yes` (or `--match no --note "..."`)
