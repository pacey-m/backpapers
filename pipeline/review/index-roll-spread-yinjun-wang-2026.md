# WTI Calendar Spread Around the Index Roll with Transient Cross-Impact (`index-roll-spread-yinjun-wang-2026`)

- Outcome: **published** on 2027-01-02 (AI-generated, unverified)
- Paper: Convex Modeling of Price Cross-Impact over Time (Vincent Yinjun-Wang, Madeleine Udell, 2026). https://arxiv.org/abs/2609.04712
- Found by: arxiv (`arxiv:2609.04712`); text used: full text (https://arxiv.org/html/2609.04712), read in memory, references and proofs removed (1,866 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The authors state a WTI calendar-spread rule around the index roll (a defined optimisation on a day-of-month return forecast) and report its net profit, and it can be computed on CL futures. The grade is low because the engine's front contract rolls before the paper's nearby contract expires, and the volume input has to be approximated.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 4.1, Setup); our own choice: Mapping of nearby and deferred to the engine's CL=F and CL2=F series.
- Rule 2: found in the paper (Section 4.1, Setup); our own choice: The expiry date formula for the nearby contract is the exchange convention, not stated in the paper.
- Rule 3: found in the paper (Section 4.1, Data); our own choice: The window starts with our data rather than 2004.
- Rule 4: found in the paper (Section 4.1, Data); our own choice: Zero-mean form of the EWMA.
- Rule 5: found in the paper (Section 4.1, Data); our own choice: Volume proxy from three contracts and a fixed price of 70 dollars.
- Rule 6: found in the paper (Section 4.1, Data)
- Rule 7: found in the paper (Section 3.1)
- Rule 8: found in the paper (Section 4.1, parameters and Section 3.2); our own choice: Distances counted in sessions.
- Rule 9: found in the paper (Section 4.1, Setup, problem (5))
- Rule 10: found in the paper (Section 4.1, Setup); our own choice: The gross limit is set equal to NAV.
- Rule 11: found in the paper (Section 4.1, Data); our own choice: Fractional weighting of the 13th scenario.
- Rule 12: found in the paper (Section 4.1, Data); our own choice: Estimation one session earlier and the two-session lead between decision and holding.

## Notes from extraction to coding
Variables and solver: s_T = 0 and all later days are 0, so optimise s_1..s_(T-1). The trade d_T = -s_(T-1) is still included in Q and in the |d| term. The problem is convex and small (under 25 variables). Solve it with ADMM in numpy, splitting z = D s (soft-threshold for the L1 term) and y = s (clip to the box). Multiply the whole objective by 1e4 for conditioning, use rho around 1, and run a fixed number of iterations (for example 5000 or until residuals are below 1e-8). Clip the final s to the bounds and set |s| < 1e-6 to 0.

Calendar: the code needs future sessions of the month. Build NYSE sessions from weekdays minus holidays (New Year, MLK, Presidents' Day, Good Friday, Memorial Day, Juneteenth from 2022, Independence Day, Labor Day, Thanksgiving, Christmas, with the usual observed-day rules), using pandas holiday tools. For past months, use the dates actually in the data for business-day numbering. The session two ahead of d comes from the same calendar and may fall in the next month. In that case, use that month's plan.

Freezing the plan: everything estimated for month M uses only rows up to the second-to-last session of month M-1, so recomputing on any later date gives the same plan. It can be cached by month.

Forecast: use only complete months before the planned month. The estimation date is one session before the previous month ends, so the last session of the previous month is not yet known; use that month's days through the estimation date. If an earlier month has no business day t, skip it for that t. Require at least 12 earlier months and 250 scenarios, otherwise hold zero.

CVaR bounds: with CVaR(-z) > 0, the long bound is min(0.5, 0.005/CVaR(-z)). With CVaR(z) > 0, the short bound is min(0.5, 0.005/CVaR(z)). If a CVaR is <= 0, the bound is 0.5.

Volume: q uses the calendar year before the planned month's year. If volume is missing or zero, fall back to q = 1,000,000 contracts. If only part of a year is available, average what exists.

e_t = (business-day index of L) - t. T = index of L minus 1. Periods with t >= T need no Lambda beyond t = T (the unwind day).

Returns are simple returns of the adjusted series. Drop non-finite values.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review index-roll-spread-yinjun-wang-2026 --match yes` (or `--match no --note "..."`)
