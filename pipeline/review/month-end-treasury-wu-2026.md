# Month-End Treasury Rally: Last Three Trading Days (`month-end-treasury-wu-2026`)

- Outcome: **published** on 2027-01-02 (AI-generated, unverified)
- Paper: Can Flow Beat the Date? Date, Dose and the Month-End Treasury Rally (Austin Wu, 2026). https://doi.org/10.5281/zenodo.25699637
- Found by: openalex (`doi:10.5281/zenodo.25699637`); text used: full text (https://zenodo.org/records/25699638/files/Can_Flow_Beat_the_Date.pdf), read in memory, references and proofs removed (4,484 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper states and backtests a calendar rule on IEF: own it for the last three trading days of each month and hold cash otherwise. It needs only daily closes and an exchange calendar, so it can be built in full on the paper's own instrument.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: 0.95, annual return: 0.0227, annual vol: 0.024
- Where: Table 11, Panel A, calendar rule in IEF, August 2005 to December 2026: return above the federal funds rate, after 1 bp per one-way trade. The same table gives a Sharpe ratio of 0.87 for 2017-2026 and 0.60 for 2021-2026.

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 5.1, Rules)
- Rule 2: found in the paper (Section 5.1, Rules); our own choice: NYSE sessions are used instead of the days on which the Fed publishes its yield curve.
- Rule 3: found in the paper (Strategy at a glance, p. 1)
- Rule 4: found in the paper (Strategy at a glance, p. 1)

## Notes from extraction to coding
On each daily decision date d, let k be the number of scheduled NYSE sessions in d's calendar month strictly after d. Target IEF = 1.0 if 2 <= k <= 4, else 0.0. Because fills are at the next close, this holds IEF from the close of T-3 to the close of T. No price lookback or warm-up is needed.

k must come from a holiday calendar built in code, not from future price rows. The NYSE holidays are: New Year's Day (moved to Monday if it falls on Sunday; not observed if it falls on Saturday, so 31 December 2021 was a session), Martin Luther King Day, Washington's Birthday, Good Friday, Memorial Day, Juneteenth (from 2022), Independence Day, Labor Day, Thanksgiving and Christmas (moved to Friday or Monday when on a weekend). Early-close days count as sessions. One-off closures such as 2018-12-05 and 2025-01-09 were not at month-end and can be ignored or listed explicitly.

The data's last month may be incomplete, so never infer T from the last available row. If the backtest's first decision date falls inside the window, take the target the rule gives for that date.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review month-end-treasury-wu-2026 --match yes` (or `--match no --note "..."`)
