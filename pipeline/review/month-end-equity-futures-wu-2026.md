# Month-End Window in US Equity Index Futures (Our Extension of a Treasury Rule) (`month-end-equity-futures-wu-2026`)

- Outcome: **published** on 2026-12-29 (AI-generated, unverified)
- Paper: Can Flow Beat the Date? Date, Dose and the Month-End Treasury Rally (Austin Wu, 2026). https://doi.org/10.5281/zenodo.25699637
- Found by: openalex (`doi:10.5281/zenodo.25699637#month-end-window-in-equity-index-futures`); text used: full text (https://zenodo.org/records/25699638/files/Supplement.pdf), read in memory, references and proofs removed (782 characters)
- One of several strategies in this paper: Month-end window in equity index futures: Apply the same calendar rule to stock index futures: long ES=F, NQ=F, RTY=F and YM=F in equal weights over the last three NYSE sessions of each month, flat otherwise, decided daily. This is our extension to another asset class; the paper tests only bonds.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The checker is right that the paper tests no equity index futures (only Treasuries, Treasury futures and government bond funds), but this entry was requested as our own cross-asset extension of the paper's calendar rule and is now labelled that way. A Treasury futures version would nearly copy the Treasury entry already in the library, while the rule on stock index futures can be tested with daily futures prices.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: our own choice: The whole rule: stock index futures (ES, NQ, RTY, YM) and equal weights
- Rule 2: found in the paper (Supplement S6, A flag against a model (bond regression)); our own choice: Applying the window to stock index futures; the paper defines it for bonds
- Rule 3: found in the paper (Supplement S16, notes to Table S17 (IEF rule)); our own choice: Use on stock futures, and the mapping to decision dates under next-close execution
- Rule 4: our own choice: The rule-based NYSE holiday calendar used to count remaining sessions

## What a second reading of the paper found
Sent back for correction before the code was written.

- The paper contains no equity index futures strategy. Its calendar rule is tested on Treasuries, Treasury futures (ZT, ZF, ZN, TN, ZB, UB) and government bond funds; stock returns appear only as a regressor. Drop this entry, or replace it with the Treasury futures calendar rule of section S12.

## Notes from extraction to coding
No price history is needed for the signal. Compute k from the decision date alone: list the weekdays after it up to the calendar month-end and remove the holidays.

Holiday details:
- Good Friday is Easter Sunday minus 2 days; use the anonymous Gregorian algorithm for Easter. It can fall at the end of March (for example 2018-03-30 and 2024-03-29), so it matters.
- MLK is the third Monday of January and Presidents' Day the third Monday of February.
- Memorial Day is the last Monday of May.
- Labor Day is the first Monday of September.
- Thanksgiving is the fourth Thursday of November.
- Juneteenth, Independence Day and Christmas move to Friday if on a Saturday and to Monday if on a Sunday.
- A Saturday 1 January does not close 31 December.

Return the full target on every decision date (0.25 each when k is 2, 3 or 4, otherwise 0 for all four). If one market has no price on a date, give it weight 0 and leave the others at 0.25.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review month-end-equity-futures-wu-2026 --match yes` (or `--match no --note "..."`)
