# Best Weekday Long in Asian Country ETFs (`best-weekday-asia-etfs-patel-2012`)

- Outcome: **published** on 2026-12-20 (AI-generated, unverified)
- Paper: Day of the Week Effect of Asian Stock Markets (Nikunj Patel, Nitesh Radadia, Juhi Dhawan, 2012). https://www.questia.com/library/journal/1P3-2738371761/day-of-the-week-effect-of-asian-stock-markets
- Found by: openalex (`title:day of the week effect of asian stock markets`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. Only the abstract is available. It names the best weekday for each of four Asian indices, which can be turned into a calendar rule on US-listed country ETFs, even though the paper itself finds no significant effect.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Weekday is the weekday of the session whose close-to-close return is to be captured. On decision date t (next session t+1, execution at t+1 close), the position earns the return of session t+2. So set the weight on date t for ETFs whose best weekday equals the weekday of session t+2; the position is exited by the same rule on the following day. Use the calendar to find the weekday of the session after next. Monday=0 ... Friday=4: INDA=2, EWH=4, EWJ=3, FXI=2. If t+2 is not a regular weekday session, hold nothing.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review best-weekday-asia-etfs-patel-2012 --match yes` (or `--match no --note "..."`)
