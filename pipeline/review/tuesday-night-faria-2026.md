# Tuesday-Only Overnight Hold in Small-Cap Growth (`tuesday-night-faria-2026`)

- Outcome: **published** on 2027-01-02 (AI-generated, unverified)
- Paper: Night Shift: Overnight Drift Anomaly in Small-Cap ETFs (Fernando Arruda de Faria, 2026). https://doi.org/10.5281/zenodo.20085878
- Found by: openalex (`doi:10.5281/zenodo.20085878#tuesday-only-overnight`); text used: full text (https://zenodo.org/records/20085879/files/night_shift_2026.pdf), read in memory, references and proofs removed (4,405 characters)
- One of several strategies in this paper: Tuesday-only overnight: Variant F4: hold IWO overnight (close to open) only for the Tuesday session and stay in cash on all other nights. A weekly calendar rule.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper defines and tests a Tuesday-only overnight variant (F4) on IWO, which the intraday option can trade from the prior close to the Tuesday open. It is a weekday calendar rule, invested about one night a week with no intraday short, so it is not a near-copy of the entry already in the library.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: 0.26, annual return: None, annual vol: None
- Where: Table 3 (Section VI), variant F4 'Tuesday only' on IWO, test window January 2014 to December 2025, 2 bps per leg. The training-window Sharpe in the same row is 0.24. Table 2's 1.80 for Tuesday is a subset statistic, not this net strategy.

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section VI, Table 3 caption and rows (variant F4, Tuesday only))
- Rule 2: found in the paper (Section IV, definition of baseline V1; dating of the overnight return in Section II.B); our own choice: Reading 'Tuesday' as the night ending at Tuesday's open (from the paper's return dating), buying at Friday's close after a Monday holiday, and deciding one minute before the close.
- Rule 3: found in the paper (Section IV, definition of baseline V1)
- Rule 4: found in the paper (Section V, paragraph on day-of-week effects); our own choice: Skipping weeks with no Tuesday session.

## Notes from extraction to coding
Intraday strategy with two decision times, "close-1" and "close"; no price signal or lookback is needed.

At "close-1": return IWO = 1.0 if the next NYSE session after today is a Tuesday, otherwise 0 or no change. It fills at today's close.

At "close": always return IWO = 0. It fills at the next session's open. This must apply on the same day as the close-1 buy.

Work out the next session from the calendar alone, never from later rows of data. Start at today + 1 day and skip weekends and NYSE holidays until a session is found, then test weekday == 1.

Holidays that matter (those that can fall on a Monday or Tuesday):
- New Year's Day: 1 January, or Monday 2 January when 1 January is a Sunday. A Saturday 1 January gives no closure.
- Martin Luther King Day: third Monday of January.
- Presidents' Day: third Monday of February.
- Memorial Day: last Monday of May.
- Juneteenth (from 2022): 19 June, or Monday 20 June when the 19th is a Sunday.
- Independence Day: 4 July, or Monday 5 July when the 4th is a Sunday.
- Labor Day: first Monday of September.
- Christmas: 25 December, or Monday 26 December when the 25th is a Sunday.

Early-close days need no special handling, since the decision times are relative to the close.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review tuesday-night-faria-2026 --match yes` (or `--match no --note "..."`)
