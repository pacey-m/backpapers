# Narrow-Box Opening-Range Breakout on the Nasdaq 100 (`narrow-orb-qqq-klinger-2026`)

- Outcome: **published** on 2026-12-29 (AI-generated, unverified)
- Paper: Opening-Range Breakouts Across 29 Markets: Out-of-Sample Evidence and the Same-Bar Ambiguity Bias in Intraday Backtests (Walter Klinger, 2026). https://doi.org/10.5281/zenodo.25252521
- Found by: openalex (`doi:10.5281/zenodo.25252521`); text used: full text (https://zenodo.org/records/25252522/files/ORB_29_markets_same_bar_bias_Klinger_2026.pdf), read in memory, references and proofs removed (823 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper's one surviving rule is a narrow-box stop-order breakout on the Nasdaq 100, which can be tested on QQQ with 1-minute bars. Its 9:00-9:30 box lies before the regular session, so the first 30 minutes after the open (also in the paper's rule set) must replace it.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 4.2, finalists table, Nasdaq 100 row); our own choice: QQQ as proxy, one trade per day, cash otherwise
- Rule 2: found in the paper (Section 3.1, rule space table); our own choice: using the after-open 30-minute box instead of the pre-open one
- Rule 3: found in the paper (Section 3.1, rule space table); our own choice: simple average of true range over prior regular sessions
- Rule 4: found in the paper (Section 3.1, rule space table (Filter)); our own choice: definition of narrow: below the 20-session median of relative box width
- Rule 5: found in the paper (Section 5); our own choice: 1-minute checks, 15:30 cut-off, weight of 1.0, tie-break on both edges
- Rule 6: found in the paper (Section 4.2, finalists table, Nasdaq 100 row)
- Rule 7: found in the paper (Section 3.2); our own choice: no re-entry and the way an entry-bar stop is executed
- Rule 8: found in the paper (Section 3.1, rule space table (Time exit)); our own choice: session close chosen for the selected rule

## Notes from extraction to coding
Decision times: every minute from 10:01 to 15:59 ("close-1"). Return 'no change' except on entry and exit, and keep the per-day work cheap (compute box, ATR and filter once per day).

Bars: the box uses the 1-minute bars covering 09:30:00-09:59:59. Trigger search starts with the bar beginning at 10:00. Use only completed bars at each decision.

Entry: if the first trigger is detected after 15:30, do not trade. Only the first trigger of the day counts. If the data has a gap and the trigger is seen late, still use the first triggering bar to set the side and levels.

Exits: after entry, check the bars that follow the trigger bar for stop or target. For the trigger bar itself, check only the stop (long: low <= E - R; short: high >= E + R). If it is hit, exit at the next decision.

Half days: the close is 13:00, so flatten at close-1 and allow no entry within the last 30 minutes.

Warm-up: no trade until 20 prior boxes and 14 prior true ranges (15 sessions) exist. Sessions with fewer than 30 minutes of opening data are skipped, apart from minor missing minutes.

All price comparisons use the same adjustment basis within the history window.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review narrow-orb-qqq-klinger-2026 --match yes` (or `--match no --note "..."`)
