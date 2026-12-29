# Turn-of-the-Month Window on Non-Equity Futures (`tom-nonequity-futures-roup-2026`)

- Outcome: **published** on 2026-12-29 (AI-generated, unverified)
- Paper: The Turn of the Month Is at the End of the Month in Jakarta: Calendar Premia in Southeast Asian Equity Markets, Their Anatomy and Decay, 2000–2026 (Abdul Roup, 2026). https://doi.org/10.5281/zenodo.24680410
- Found by: openalex (`doi:10.5281/zenodo.24680410#turn-of-the-month-window-on-non-equity-futures`); text used: full text (https://zenodo.org/records/24680411/files/paper.pdf), read in memory, references and proofs removed (1,911 characters)
- One of several strategies in this paper: Turn-of-the-Month Window on Non-Equity Futures: Apply the same window (last session of the month plus the first three of the next) as an equal-weight long position in ZN=F, ZB=F, GC=F, SI=F, HG=F, CL=F, ZC=F, ZS=F, LE=F, 6E=F, 6J=F and 6A=F, flat on other days, deciding daily.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper's timing rule (long only on the last trading day of the month and the first three of the next, cash otherwise) can be applied unchanged to non-equity futures with daily settlement prices. The paper itself tests only equities, so this is a transfer of the authors' rule to another market, not a result they report.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: The paper reports no figure for non-equity markets; the Sharpe ratios in its Table 4 are for stock indices only.

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: our own choice: The twelve futures markets; the paper tests only equity indices and Indonesian stocks.
- Rule 2: found in the paper (Section 2, Window definition); our own choice: Counting sessions on the NYSE calendar.
- Rule 3: found in the paper (Section 7, Limitations (6)); our own choice: The two-session lead in the decision, which the engine's next-close execution requires.
- Rule 4: found in the paper (Section 2, Strategy accounting); our own choice: Equal 1/12 notional weights across the twelve futures.
- Rule 5: found in the paper (Section 2, Strategy accounting)

## What a second reading of the paper found
Sent back for correction before the code was written.

- The rules trade bond, metal, energy, agricultural and currency futures, but the paper has no non-equity strategy, not even as a side test; it studies only Indonesian, Malaysian and Singapore equities. Replace with its long-window-only, else-cash rule on those indices (JKSE, KLSE, STI) or close country ETFs.

## Notes from extraction to coding
Build the NYSE session calendar in code with numpy/pandas/math, covering at least the year after the decision date. Holidays:
- New Year's Day (Sunday moves to Monday; no holiday when 1 January is a Saturday)
- Martin Luther King Day (third Monday of January)
- Presidents' Day (third Monday of February)
- Good Friday (compute Easter)
- Memorial Day (last Monday of May)
- Juneteenth from 2022, 4 July and 25 December (Saturday moves to Friday, Sunday to Monday)
- Labor Day (first Monday of September)
- Thanksgiving (fourth Thursday of November)
- one-off closures 2018-12-05 and 2025-01-09

Let s be the second session after the decision date t. s is in the window if it is the last session of its month, or the first, second or third session of its month.

If s is in the window and no position is held, return 1/12 for each future. If s is not in the window and positions are held, return all zeros. Otherwise return 'no change'. This also covers a first decision that falls inside the window: enter immediately.

If a future has no price on the decision date, leave its weight at zero and do not redistribute it.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review tom-nonequity-futures-roup-2026 --match yes` (or `--match no --note "..."`)
