# 10:00 Range Retest on the Nasdaq-100 (`range-retest-1000-qqq-syed-2026`)

- Outcome: **published** on 2026-12-29 (AI-generated, unverified)
- Paper: The 10:00 Range Retest: An Original Intraday NAS100 Strategy - Definition and Quantitative Evaluation (Abdul Rasheed Syed, 2026). https://doi.org/10.5281/zenodo.24435864
- Found by: openalex (`doi:10.5281/zenodo.24435864`); text used: full text (https://zenodo.org/records/24435865/files/Syed_10am_Range_Retest_Research_Paper.pdf), read in memory, references and proofs removed (1,497 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper defines a rule-based intraday breakout-and-retest strategy on the Nasdaq-100 that can be run on 1-minute QQQ bars. QQQ replaces the CFD, and the overnight target levels are not available.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 2, Strategy Definition); our own choice: QQQ as instrument; decision and fill timing
- Rule 2: found in the paper (Section 2.1, The range); our own choice: skipping days with zero width or missing bars
- Rule 3: found in the paper (Section 2.2, The break)
- Rule 4: found in the paper (Section 2.3, The retest entry); our own choice: market order after the touch instead of a limit order
- Rule 5: found in the paper (Section 2.4, The stop); our own choice: fractal definition and confirmation timing
- Rule 6: found in the paper (Section 2.5, The target); our own choice: overnight levels omitted; regular-hours levels only
- Rule 7: found in the paper (Section 6, Risk and Position Sizing); our own choice: 200% exposure cap
- Rule 8: found in the paper (Section 2.6, The exit); our own choice: checks on 1-minute bars with fills one minute later

## Notes from extraction to coding
Use 1-minute bars labelled by their open time. The range uses bars opening 10:00 to 10:29. The break bar opens at 10:30 or later, so the first decision that can see it is 10:31. The retest bar must open after the break bar and no later than 15:29. Decision times are every minute from 10:31 to 15:58, plus 'close-1'.

It is simplest to recompute the day's whole state (break, cancel, retest bar, S, T, stopped or target hit) from the bars available at each decision. That guarantees one trade per day. Return a weight only at entry and at exit, and 'no change' otherwise.

If the retest bar itself has already touched S, or closed beyond the opposite edge, still enter at that decision, because the paper's limit order would have filled and then stopped out. Exit at the next decision. The retest bar does not count for the cancel condition.

If the retest signal appears at the 'close-1' decision (possible on half days), do not enter. On half days no entry may come at or after close-1.

If the previous session's bars are unavailable, omit those two levels.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review range-retest-1000-qqq-syed-2026 --match yes` (or `--match no --note "..."`)
