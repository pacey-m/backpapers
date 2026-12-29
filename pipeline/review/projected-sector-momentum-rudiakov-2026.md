# Sector Momentum Traded Once per Twenty Sessions (Projected Allocation) (`projected-sector-momentum-rudiakov-2026`)

- Outcome: **published** on 2026-12-29 (AI-generated, unverified)
- Paper: One Rebalance, Twenty Signals (Eitan Rudiakov, 2026). https://doi.org/10.5281/zenodo.25719511
- Found by: openalex (`doi:10.5281/zenodo.25719511`); text used: full text (https://zenodo.org/records/25719512/files/Quantpedia-Paper.pdf), read in memory, references and proofs removed (1,845 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper gives a complete trading rule (a top-three sector momentum basket, blended over the last twenty selections and traded every twentieth session) on nine long-lived sector ETFs that need only daily closes.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: 0.101, annual vol: 0.177
- Where: Table 3, p. 7, Projected rule, later period January 2016 to November 2026: geometric annual growth and volatility averaged over all twenty schedules, net of 5 bp costs. No Sharpe ratio is reported.

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 04, Data and timeline, p. 5)
- Rule 2: found in the paper (Section 04, Data and timeline, p. 5); our own choice: Running only phase zero out of the twenty schedules.
- Rule 3: found in the paper (Section 01, A rule with a transparent moving target, p. 2)
- Rule 4: found in the paper (Section 01, p. 2)
- Rule 5: found in the paper (Section 02, equation (2), p. 3)
- Rule 6: found in the paper (Section 04, Trading instructions, p. 5)

## Notes from extraction to coding
Timing: the paper forms the basket for close t from returns through t-1 and trades at close t. Deciding on session t-1 with data through t-1 and filling at the next close reproduces this exactly, so do not add any extra lag.

Session counting: the history window will not reach back to the anchor, so count sessions from the calendar. Use n = np.busday_count('2016-01-19', decision_date, holidays=nyse_holidays) and rebalance when n % 20 == 0.

NYSE holidays from 2016 to at least 2035:
- New Year's Day: moved to Monday if it falls on Sunday, not observed if it falls on Saturday.
- Third Monday of January and third Monday of February.
- Good Friday.
- Last Monday of May.
- Juneteenth, from 2022 only: Saturday moves to Friday, Sunday to Monday.
- 4 July and 25 December: Saturday moves to Friday, Sunday to Monday.
- First Monday of September and fourth Thursday of November.
- One-off closures on 2018-12-05 and 2025-01-09.

The pandas holiday tools or a hard-coded list are both acceptable.

First decision: the paper has positions already active at the start of a period. If nothing is held on the first call, set the target computed as of the most recent scheduled decision date (n % 20 == 0 at or before today), using data up to that date only.

The calculation needs at least 126 + 19 + 1 = 146 sessions of history; return no change if there are fewer. Sort by return descending, then ticker ascending.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review projected-sector-momentum-rudiakov-2026 --match yes` (or `--match no --note "..."`)
