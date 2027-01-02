# Front-Running the Goldman Roll with Commodity Calendar Spreads (`goldman-roll-mou-2011`)

- Outcome: **published** on 2027-01-02 (AI-generated, unverified)
- Paper: Limits to Arbitrage and Commodity Index Investment (Yiqun Mou, 2011). https://doi.org/10.7916/d8h41zdd
- Found by: openalex (`doi:10.7916/d8h41zdd`); text used: full text (https://academiccommons.columbia.edu/doi/10.7916/D8DR32JG/download), read in memory, references and proofs removed (20,045 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper defines and tests a calendar-spread strategy that front-runs the S&P GSCI roll on a fixed monthly schedule. The signal is purely the calendar, and 18 of its 19 commodity futures are available with front and next contracts.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: 2.75, annual return: 0.0371, annual vol: 0.0135
- Where: Table 4.3, Panel A (annualised by month), Strategy 1, Total portfolio of 19 commodities, 2000 to March 2010; unlevered excess returns before transaction costs.

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Chapter 2, Introduction (also Section 3, Table 3.1)); our own choice: Gasoil is dropped and CME contracts stand in for some ICE contracts because of data availability.
- Rule 2: found in the paper (Section 3.1, The Goldman Roll, and Table 3.1)
- Rule 3: found in the paper (Section 4.2, Front-Running the Goldman Roll); our own choice: Using the front and next contracts of the data for the maturing and deferred contracts.
- Rule 4: found in the paper (Section 4.2, definition of Strategy 1); our own choice: NYSE sessions as business days; deciding one session before each fill.
- Rule 5: found in the paper (Section 4.2, definition of Strategy 1)
- Rule 6: found in the paper (Section 4.2, sector and total portfolios)
- Rule 7: found in the paper (Section 4.2, excess return definition); our own choice: Cash earns nothing in the engine.

## Notes from extraction to coding
Roll-window positions depend on the future session calendar, so build a deterministic NYSE calendar in code and do not infer month ends from the price index. Include weekends and the holidays New Year (Sunday moves to Monday; a Saturday New Year is not observed), MLK Day, Presidents' Day, Good Friday (Easter computus), Memorial Day, Juneteenth (from 2022), Independence Day, Labor Day, Thanksgiving and Christmas (observed days), plus the special closures 2018-12-05 and 2025-01-09.

On decision date t, let s be the next session. Let rem be the number of sessions after s in its month (0 = last session) and bd its 1-based ordinal in the month. If rem is 1 to 5, the roll month is the month after s (December rolls over to January) and f = (6 - rem)/5. If rem = 0, same roll month and f = 1. If bd is 1 to 4, the roll month is s's month and f = 1. If bd is 5, 6, 7 or 8, f = 0.8, 0.6, 0.4 or 0.2. Otherwise f = 0. The two kinds of window never overlap.

Return targets only when (roll month, f) for s differs from the same quantity for t; otherwise return no change. The target for f = 0 is all zeros.

If either leg of a commodity has no price on date t (or a stale or missing series), drop that commodity and compute N from the remaining rolling ones. Energy rolls every month, so N is normally at least 5. Keep the sum of absolute weights at or just below 2 to avoid floating-point breaches (for example multiply by 0.9999).

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review goldman-roll-mou-2011 --match yes` (or `--match no --note "..."`)
