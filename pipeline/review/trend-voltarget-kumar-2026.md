# 200-Day Trend Filter with a 15% Volatility Target on the S&P 500 (`trend-voltarget-kumar-2026`)

- Outcome: **published** on 2026-12-29 (AI-generated, unverified)
- Paper: Backtest Validator: a test battery for killing false positives in trading-signal research (Naresh Kumar Parveen Kumar, 2026). https://doi.org/10.5281/zenodo.25536055
- Found by: openalex (`doi:10.5281/zenodo.25536055`); text used: full text (https://zenodo.org/records/25536056/files/backtest-validator-paper.pdf), read in memory, references and proofs removed (2,787 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper's first case study, the Crash Replay rule (a 200-day trend filter sized to a 15% volatility target on the S&P 500), needs only daily closes. The second reader is right that this is the lead candidate, so it replaces turn-of-the-month, which moves to the other strategies.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 4.1, Crash Replay's trend rule); our own choice: Simple average of daily closes, strictly above.
- Rule 2: found in the paper (Section 6, Reproducibility); our own choice: Reading 20 as the volatility window; sample standard deviation and annualisation with 252.
- Rule 3: found in the paper (Section 4.1, Crash Replay's trend rule); our own choice: Daily reset to target with no band. The 100% cap follows the paper's position range of -1 to 1 (Section 2.1).
- Rule 4: found in the paper (Section 2.1, data, timing and costs); our own choice: Zero interest on cash; the estimate of time out of the market.

## What a second reading of the paper found
Sent back for correction before the code was written.

- The entry codes turn-of-the-month, a later case study. The paper's lead candidate (first case study, CLI example `trend200_vt15_20`) is the Crash Replay trend rule: hold the S&P 500 only above its 200-day average, sized to 15% volatility (apparently 20-day estimate, position at most 100%), otherwise cash. It is computable from SPY. (the paper: "invested only while the S&P 500 is above its 200-day average")

## Notes from extraction to coding
The first decision needs 200 closes, which the warm-up history supplies. If fewer than 200 closes are available, return weight 0. Use pandas std with ddof=1 on the 20 returns. If volatility is zero or not finite while the trend is up, use weight 1.0. Return a target on every decision date.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review trend-voltarget-kumar-2026 --match yes` (or `--match no --note "..."`)
