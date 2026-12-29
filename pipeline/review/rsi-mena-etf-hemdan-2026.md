# Monthly RSI Oversold/Overbought Rule on MENA Country ETFs (`rsi-mena-etf-hemdan-2026`)

- Outcome: **published** on 2026-12-29 (AI-generated, unverified)
- Paper: Testing Weak-Form Market Efficiency in MENA Equity Markets: Evidence from Traditional Econometrics and Machine Learning Approaches (Mostafa Mohamed Hemdan, 2026). https://doi.org/10.64190/abj.2026.82
- Found by: openalex (`doi:10.64190/abj.2026.82`); text used: full text (https://aradojournal.org/index.php/abj/article/download/82/151), read in memory, references and proofs removed (13,371 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper's only fully defined trading rule is a 14-period RSI 30/70 rule on monthly index closes, which needs only prices. Five of its eleven markets, including Kuwait, have a usable US-listed country ETF.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 3.1); our own choice: Equal 20% slices, the five ETF proxies and combining the markets into one portfolio
- Rule 2: found in the paper (Section 3.2.5)
- Rule 3: found in the paper (Section 3.2.5); our own choice: Seeding with simple means, the zero-loss case and the minimum history
- Rule 4: found in the paper (Section 3.2.5); our own choice: The 20% position size
- Rule 5: found in the paper (Section 3.2.5); our own choice: Reading the signal as going to cash, with no short
- Rule 6: found in the paper (Section 3.2.5); our own choice: Carrying the position between signals, replaying the window and the expected time in cash

## What a second reading of the paper found
Sent back for correction before the code was written.

- The rules drop Kuwait because KWT starts in 2020, but the paper tests it (Section 3.1, Table A.6) and nothing forces the exclusion. Add KWT as a fifth market with 20% slices, its slice staying in cash until 15 month-end closes exist, so the backtest need not be delayed. (the paper: "Egypt, Bahrain, Kuwait, Oman, Qatar, Saudi Arabia")

## Notes from extraction to coding
Resample to the last available close of each calendar month up to the decision date; the decision date is itself a month-end. Drop leading missing values per ETF before counting month-ends (KWT starts in 2020). The first RSI value exists once there are 14 changes (15 month-end closes). If average gain and average loss are both zero, treat RSI as 50. Use strict inequalities (<30, >70). Target weight is 0.20 for a held slice and 0 otherwise; do not redistribute idle slices. 'Current holding' means the ETF has a non-zero position now.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review rsi-mena-etf-hemdan-2026 --match yes` (or `--match no --note "..."`)
