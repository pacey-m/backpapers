# Rising Regression Channel Bought at Its Lower Band (`regression-channel-zhang-2026`)

- Outcome: **published** on 2027-01-01 (AI-generated, unverified)
- Paper: Testing the Premises Behind Popular Technical-Analysis Scripts under Pre-Registration (Henry Zhang, 2026). https://arxiv.org/abs/2612.02302
- Found by: arxiv (`arxiv:2612.02302`); text used: full text (https://arxiv.org/html/2612.02302), read in memory, references and proofs removed (1,638 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper states the regression-channel rule with its thresholds, timing and universe, and reports what it earned. It can be built from daily price bars on 11 of the authors' 12 instruments; IBIT is in the paper's universe but is left out because its prices start in January 2024 and the engine requires them from 2023-01-01 or earlier.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: 1.655, annual return: None, annual vol: None
- Where: Section 6.2: P2 in the discovery window only (April 2019 to August 2023), net of 5 bps per trade, on the original bars that were not split-adjusted (+16.26 bps per session). In validation (September 2023 to February 2025) the same run had a Sharpe of -2.589. No Sharpe is given for the split-adjusted run, which earned +14.72 bps per session in discovery and -22.64 in validation (Table 1).

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 3.1); our own choice: IBIT is dropped because its prices start only in January 2024, too late for the engine.
- Rule 2: found in the paper (Section 2, introduction)
- Rule 3: found in the paper (Section 2.1, P2); our own choice: Regression on raw closes; the paper does not give the feature formulas.
- Rule 4: found in the paper (Section 2.1, P2); our own choice: Range measured from the 20-session highs and lows.
- Rule 5: found in the paper (Section 3.3)
- Rule 6: found in the paper (Section 2, introduction); our own choice: The remark on how often the book is in cash is our expectation.

## What a second reading of the paper found
Sent back for correction before the code was written.

- IBIT is dropped from the universe. The paper's universe has twelve names including IBIT, which trades in validation and holdout. It is a US-listed ETF, and this rule needs only 20 sessions of history. Include IBIT, eligible once it has 20 daily bars from January 2024. (the paper: "SPY, QQQ, IWM, NVDA, AAPL, MSFT, AMZN, GOOGL, META, TSLA, AVGO, and IBIT")

## Notes from extraction to coding
Use intraday mode with one bar per day and two decision times: "close-1" and "close". At "close-1" return all-zero weights, which fills at today's close and exits the positions bought at this morning's open. At "close" compute the signals from the 20 most recent daily bars including today and return the target weights (1/N for qualifiers, 0 for the rest), which fill at the next session's open. Skip a name if it has fewer than 20 valid bars, if highest high equals lowest low, or if the closes have zero variance. Use split-adjusted prices consistently across the 20-bar window. Early-close days need no special handling. Do not add IBIT.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review regression-channel-zhang-2026 --match yes` (or `--match no --note "..."`)
