# Turn-of-the-Month Effect in Stacks (`stacks-turn-of-month-can-ergun-2024`)

- Outcome: **published** on 2027-01-02 (AI-generated, unverified)
- Paper: Calendar Anomalies in NFT Coins (Zeliha Can Ergün, 2024). https://doi.org/10.30784/epfad.1393529
- Found by: openalex (`doi:10.30784/epfad.1393529#turn-of-the-month-effect-in-stacks`); text used: full text (https://dergipark.org.tr/en/download/article-file/3549002), read in memory, references and proofs removed (9,524 characters)
- One of several strategies in this paper: Turn-of-the-month effect in Stacks: Long Stacks (STX4847-USD) for the returns of the last day of each month and the first three days of the next, in cash otherwise, run daily. The paper finds this effect significant only for Stacks.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper finds significantly higher Stacks returns on the last day of the month and the first three days of the next, which daily crypto data can trade directly, although the paper tests no portfolio. The signal is a monthly turn-of-month window, distinct from the month-of-the-year entry already in the library.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 4, p. 55, text above Table 10); our own choice: Position of 100% of NAV or cash, decided once a day.
- Rule 2: found in the paper (Section 3, p. 50, text around equation (5))
- Rule 3: found in the paper (Section 3, p. 50, on the daily price timing); our own choice: Deciding two calendar days ahead so that the next-close fill captures exactly the window's returns.
- Rule 4: our own choice: No filters or stops, and cash outside the window.

## Notes from extraction to coding
Use calendar-date arithmetic on the decision date, not positions in the price index: u = t + pd.Timedelta(days=2); is_last = (u + pd.Timedelta(days=1)).month != u.month; hold = is_last or u.day <= 3. No lookback or warm-up is needed beyond having an STX price on the decision date, so the rule applies from the first available date (late October 2019). Return the target weight (1.0 or 0.0) on every decision date. Using t + 2 is not look-ahead, since only the calendar is used. The ticker is STX4847-USD; STX-USD is a different coin.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review stacks-turn-of-month-can-ergun-2024 --match yes` (or `--match no --note "..."`)
