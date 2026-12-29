# Treasury Bond Futures Month-End Trade (`bond-month-end-taylor-casamayor-2026`)

- Outcome: **published** on 2026-12-29 (AI-generated, unverified)
- Paper: Do Popular Day-Trading Strategies Work (Taylor-Casamayor, 2026). https://doi.org/10.5281/zenodo.25508780
- Found by: openalex (`doi:10.5281/zenodo.25508780#treasury-bond-month-end`); text used: full text (https://zenodo.org/records/25508781/files/Do%20Popular%20Day-Trading%20Strategies%20Work.pdf), read in memory, references and proofs removed (3,177 characters)
- One of several strategies in this paper: Treasury bond month-end: Buy Treasury bond futures (ZB=F) for the last few trading days of each month and exit at month-end, using daily rebalancing; the paper reports it worked in 2011-2020 and then stopped.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper reports a swing rule that buys Treasury bond futures in the last days of each month, which can be tested with daily ZB=F settlements. The number of days, the exact entry and exit and the position size are not stated, so these are our choices.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Results, section 'Markets change'); our own choice: The 30-year contract (ZB=F) and long-or-flat only
- Rule 2: found in the paper (Results, section 'Markets change'); our own choice: Exactly 3 sessions, with entry and exit at the close
- Rule 3: our own choice: Notional exposure of 100% of NAV
- Rule 4: our own choice: NYSE calendar used to count sessions left in the month

## Notes from extraction to coding
For decision date t, k = number of NYSE sessions strictly after t within the same calendar month. Return {'ZB=F': 1.0} if k is 2, 3 or 4, else 0.0. This gives exposure from the close of the fourth-to-last session to the close of the last session.

Compute k from a calendar rule, not from the price index, since future dates are not available. Take weekdays after t in the month and remove the scheduled NYSE holidays:
- New Year's Day: observed on Monday if it falls on Sunday; no closure on the preceding Friday if it falls on Saturday.
- Martin Luther King Day and Washington's Birthday.
- Good Friday, computed from the Easter date.
- Memorial Day (last Monday of May).
- Juneteenth, from 2022.
- Independence Day.
- Labor Day.
- Thanksgiving (fourth Thursday of November).
- Christmas.

Juneteenth, Independence Day and Christmas move to Friday if on Saturday and to Monday if on Sunday. Ignore unscheduled closures. Returning 'no change' while the target is unchanged is fine.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review bond-month-end-taylor-casamayor-2026 --match yes` (or `--match no --note "..."`)
