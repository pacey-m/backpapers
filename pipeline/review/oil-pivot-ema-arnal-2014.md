# Intraday Crude Oil Pivot Break with EMA Crossover (`oil-pivot-ema-arnal-2014`)

- Outcome: **published** on 2027-01-02 (AI-generated, unverified)
- Paper: Investment Trading and Strategy Development (Alexander F. Arnal, Ethan Andrew Patrick, Chuka Ebi, 2014). https://digitalcommons.wpi.edu/iqp-all/1639
- Found by: openalex (`title:investment trading and strategy development`); text used: full text (https://digital.wpi.edu/downloads/s4655h213), read in memory, references and proofs removed (6,944 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper's crude oil system has a computable intraday signal (a 7/20 EMA pair on 15-minute bars plus a break of Woodie's pivot) with stated exits, and USO can stand in for crude futures. It is only a loose copy, because the trading hours, leverage and the authors' discretionary judgement cannot be reproduced.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 3.3, Strategy Fundamentals); our own choice: 5-minute checking interval and use of USO
- Rule 2: found in the paper (Section 3.3, Exponential Moving Average Crossover); our own choice: smoothing constant and continuity across sessions
- Rule 3: found in the paper (Section 3.3, Woodies Pivots); our own choice: previous regular session of USO as the time frame
- Rule 4: found in the paper (Section 3.3, Using a Combination); our own choice: definitions of a break and of widening; first-bar handling
- Rule 5: found in the paper (Section 3.3, Using a Combination); our own choice: the mirrored short side's exact definitions
- Rule 6: found in the paper (Section 3.3, Strategy Fundamentals); our own choice: start at 09:30 and forced exit at 12:00
- Rule 7: found in the paper (Section 3.3, Using a Combination); our own choice: tick to percentage conversion and re-entry handling
- Rule 8: found in the paper (Section 3.3, Strategy Fundamentals); our own choice: cap of 2.0 times NAV

## Notes from extraction to coding
Request 5-minute bars and build 15-minute bars in code (09:30-09:45, 09:45-10:00, and so on). Decision times are every 5 minutes from 09:45 to 12:00 inclusive; entry conditions are evaluated only at quarter-hour times up to 11:45. Use only bars completed at the decision time. The previous session's open, high and low come from its full 09:30-16:00 bars (open = first bar's open). Compute the EMAs on a trailing window of completed 15-minute bars that spans several sessions (at least about 200 bars); seed with the first close. Skip entries if there is no previous session or fewer than 20 bars of history. Return rules are percentages, so the 2020 reverse split of USO needs no special handling. If a position is somehow still open on a later day (for example a missed 12:00 decision on a short session), close it at the first decision.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review oil-pivot-ema-arnal-2014 --match yes` (or `--match no --note "..."`)
