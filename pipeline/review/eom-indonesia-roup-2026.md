# Turn-of-the-Month Window in Southeast Asian Equity ETFs (`eom-indonesia-roup-2026`)

- Outcome: **published** on 2026-12-29 (AI-generated, unverified)
- Paper: The Turn of the Month Is at the End of the Month in Jakarta: Calendar Premia in Southeast Asian Equity Markets, Their Anatomy and Decay, 2000–2026 (Abdul Roup, 2026). https://doi.org/10.5281/zenodo.24680410
- Found by: openalex (`doi:10.5281/zenodo.24680410`); text used: full text (https://zenodo.org/records/24680411/files/paper.pdf), read in memory, references and proofs removed (1,911 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper's headline rule, holding each index only from the last trading day of a month through the third of the next, needs only calendar dates and daily closes, and US-listed country ETFs cover all three markets. The earlier entry used the last-two-days variant, which the author says was selected after looking at the data.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: 0.5, annual return: 0.0446, annual vol: 0.097
- Where: Table 4, p. 6: Jakarta index, window W(-1,+3), gross of costs, Jan 2000 to Nov 2026. This is one market only; the paper gives no three-market portfolio. Gross Sharpe is 0.16 for Kuala Lumpur and 0.52 for Singapore, and Jakarta's net Sharpe at 25 bps one-way is -0.14.

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 2, Window definition, p. 3); our own choice: Counting the window in NYSE sessions.
- Rule 2: found in the paper (Section 2, Data, p. 3); our own choice: ETF proxies and equal one-third weights across the three markets.
- Rule 3: found in the paper (Section 2, Window definition, p. 3); our own choice: The decision-date offset follows from the engine's next-close execution.
- Rule 4: found in the paper (Section 2, Strategy accounting, pp. 3-4)
- Rule 5: found in the paper (Section 2, Strategy accounting, p. 4); our own choice: Letting weights drift inside the window.

## Notes from extraction to coding
The window test needs the dates of future sessions, which are not in the price history, so build the NYSE calendar in code. Take weekdays and remove these holidays: New Year's Day (Monday if it falls on Sunday, not observed if on Saturday), MLK Day, Washington's Birthday, Good Friday, Memorial Day, Juneteenth (from 2022), Independence Day, Labor Day, Thanksgiving and Christmas (the last three fixed-date ones move to Friday or Monday when on a weekend). Also remove the special closures 2018-12-05 and 2025-01-09.

Let s be the second session after decision date t. s is in the window if it is the last session of its month or one of the first three sessions of its month.

If s is in the window and no position is held, return 1/3 in each ETF. If s is in the window and a position is held, return no change. If s is not in the window and a position is held, return all zeros. Otherwise return no change. On the first decision, enter immediately if s is in the window.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review eom-indonesia-roup-2026 --match yes` (or `--match no --note "..."`)
