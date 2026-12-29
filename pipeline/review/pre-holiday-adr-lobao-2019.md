# Day-of-the-Week Effect in ADRs (`pre-holiday-adr-lobao-2019`)

- Outcome: **published** on 2026-12-29 (AI-generated, unverified)
- Paper: Seasonal anomalies in the market for American depository receipts (Júlio Lob�ão, 2019). https://doi.org/10.1108/jefas-09-2018-0088
- Found by: openalex (`doi:10.1108/jefas-09-2018-0088#adr-day-of-the-week-effect`); text used: full text (https://revistas.esan.edu.pe/index.php/jefas/article/download/72/55), read in memory, references and proofs removed (9,673 characters)
- One of several strategies in this paper: ADR Day-of-the-Week Effect: Hold emerging and developed international-equity proxies (EEM, EFA) only over the Wednesday, Thursday and Friday sessions, which were stronger than Monday in the paper, mainly for emerging-market ADRs; daily decisions.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper tests a day-of-the-week effect on ADR indices and reports which weekdays earned significantly more than Monday. That can be traded with daily closes of international-equity ETFs, although the authors state no trading rule of their own.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Abstract, Design/methodology/approach); our own choice: ETF proxies EEM and EFA, and the equal 50/50 split
- Rule 2: found in the paper (Section 4.1, day-of-the-week results (Table VI)); our own choice: Turning significant regression coefficients into holding days
- Rule 3: found in the paper (Section 4.1, day-of-the-week results (Table VI)); our own choice: Turning significant regression coefficients into holding days
- Rule 4: found in the paper (Section 3, Data and methodology); our own choice: Execution timing and holiday handling
- Rule 5: our own choice: Cash for uninvested capital and no additional filters

## Notes from extraction to coding
On each decision date d, find the second NYSE session after d without using future price data. Build the holiday calendar deterministically: New Year's Day, Martin Luther King Day, Presidents' Day, Good Friday, Memorial Day, Juneteenth (from 2022), Independence Day, Labor Day, Thanksgiving and Christmas, with the NYSE weekend-observance rules (a Saturday New Year's Day is not observed on the preceding Friday). Also include the one-off closures 2018-12-05 and 2025-01-09.

Target EEM = 0.5 if that session's weekday is Wednesday, Thursday or Friday, else 0. Target EFA = 0.5 if it is Thursday, else 0.

In a normal week, EEM is targeted on decisions made Monday, Tuesday and Wednesday. EFA is targeted only on the Tuesday decision. Return the full target on every date, including zeros. No warm-up is needed.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review pre-holiday-adr-lobao-2019 --match yes` (or `--match no --note "..."`)
