# Day-of-the-Week Effect in ADRs (`adr-day-of-week-lobao-2019`)

- Outcome: **published** on 2027-01-02 (AI-generated, unverified)
- Paper: Seasonal anomalies in the market for American depository receipts (Júlio Lob�ão, 2019). https://doi.org/10.1108/jefas-09-2018-0088
- Found by: openalex (`doi:10.1108/jefas-09-2018-0088#adr-day-of-the-week-effect`); text used: full text (https://revistas.esan.edu.pe/index.php/jefas/article/download/72/55), read in memory, references and proofs removed (9,673 characters)
- One of several strategies in this paper: ADR Day-of-the-Week Effect: Hold emerging and developed international-equity proxies (EEM, EFA) only over the Wednesday, Thursday and Friday sessions, which were stronger than Monday in the paper, mainly for emerging-market ADRs; daily decisions.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper measures a weekday pattern in ADR index returns but trades nothing and has no strategy of its own, so it can be built as a plain trade on that finding. It uses the weekly cycle, which is distinct from the month, turn-of-month and holiday entries already in the library.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 3, Data and methodology (index descriptions)); our own choice: EEM and EFA as proxies, and the 50/50 split between the legs
- Rule 2: found in the paper (Section 4.1, day-of-the-week discussion and Table VI); our own choice: Turning the regression finding into a long position
- Rule 3: found in the paper (Section 4.1, day-of-the-week discussion and Table VI); our own choice: Turning the regression finding into a long position; EFA as the developed-market proxy
- Rule 4: found in the paper (Section 4.1, day-of-the-week discussion); our own choice: Staying in cash on Monday and Tuesday, with no short position on Monday
- Rule 5: found in the paper (Section 3, Data and methodology); our own choice: Deciding two sessions ahead from the exchange calendar, as the engine fills orders at the next close

## Notes from extraction to coding
The decision at close t sets the position that earns the return of session t+2. For example, a Monday decision with a normal week gives s = Wednesday, so EEM is bought at Tuesday's close. EEM is normally bought at Tuesday's close and sold at Friday's close; EFA is bought at Wednesday's close and sold at Thursday's close.

Finding s needs dates after t, which are not in the price data, so build the NYSE holiday calendar in code with numpy and pandas only:
- New Year's Day: a Sunday holiday moves to Monday; a Saturday one is not observed.
- Martin Luther King Day: third Monday of January.
- Presidents' Day: third Monday of February.
- Good Friday: from the Easter computus.
- Memorial Day: last Monday of May.
- Juneteenth: from 2022, Saturday moves to Friday and Sunday to Monday.
- Independence Day: Saturday moves to Friday and Sunday to Monday.
- Labor Day: first Monday of September.
- Thanksgiving: fourth Thursday of November.
- Christmas: Saturday moves to Friday and Sunday to Monday.
- One-off closures: 2018-12-05 and 2025-01-09.

Half-day sessions count as normal sessions. No price history or warm-up is needed, so the first decision can be made on the first available date. Return the full target vector on each date, or 'no change' when the target equals the previous one.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review adr-day-of-week-lobao-2019 --match yes` (or `--match no --note "..."`)
