# Turn-of-the-Month Effect in ADRs (`adr-turn-of-month-lobao-2019`)

- Outcome: **published** on 2026-12-29 (AI-generated, unverified)
- Paper: Seasonal anomalies in the market for American depository receipts (Júlio Lob�ão, 2019). https://doi.org/10.1108/jefas-09-2018-0088
- Found by: openalex (`doi:10.1108/jefas-09-2018-0088#adr-turn-of-month`); text used: full text (https://revistas.esan.edu.pe/index.php/jefas/article/download/72/55), read in memory, references and proofs removed (9,673 characters)
- One of several strategies in this paper: ADR turn-of-month: Long the same ADR basket from the last session of a month through the third session of the next month, in cash otherwise; daily rebalancing.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper defines the turn-of-the-month window exactly (last trading day of a month plus the first three of the next) and says investors could have earned more by trading ADRs in it. It can be tested with daily closes of a liquid non-US equity ETF.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 3, Data and methodology, p. 247); our own choice: VEU as the tradable proxy, and choosing the S&P ADR series (the first listed) among the four
- Rule 2: found in the paper (Section 4.1, turn-of-the-month discussion (Table VIII))
- Rule 3: found in the paper (Section 4.1, after Table VIII); our own choice: The order timing, which follows from the engine executing at the next session's close
- Rule 4: our own choice: Cash outside the window and no short leg

## Notes from extraction to coding
The strategy sees prices only up to d, so it must work out the next two NYSE sessions itself from a deterministic holiday calendar. That calendar is weekends plus: New Year's Day (a Sunday holiday moves to Monday; a Saturday one is not observed on the preceding Friday), Martin Luther King Day (third Monday of January), Presidents' Day (third Monday of February), Good Friday (computed from Easter), Memorial Day (last Monday of May), Juneteenth (from 2022), Independence Day, Labor Day (first Monday of September), Thanksgiving (fourth Thursday of November) and Christmas. For Juneteenth, Independence Day and Christmas, a Saturday holiday moves to Friday and a Sunday one to Monday. Unscheduled closures (for example 2018-12-05 and 2025-01-09) may be listed explicitly or ignored.

Let s = the second NYSE session after d. s is in the window if it is the last session of its month (the next session falls in another month) or if it is among the first three sessions of its month. Return weight 1.0 if so and 0.0 otherwise. 'No change' is fine when the target equals the current position.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review adr-turn-of-month-lobao-2019 --match yes` (or `--match no --note "..."`)
