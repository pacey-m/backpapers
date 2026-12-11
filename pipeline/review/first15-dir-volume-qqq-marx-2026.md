# Nasdaq-100 First-15-Minutes Direction with Volume Day Filter (`first15-dir-volume-qqq-marx-2026`)

- Outcome: **published** on 2026-12-11 (AI-generated, unverified)
- Paper: The Opening Gap and Intraday Breakouts in Nasdaq-100 Futures: Day Selection, Replication and Data Quality (Ludwig J. Marx, 2026). https://doi.org/10.2139/ssrn.7740185
- Found by: ssrn (`doi:10.2139/ssrn.7740185#first-minutes-direction-and-volume-day-selection`); text used: abstract only (no open full text)
- One of several strategies in this paper: First-minutes direction and volume day selection: Trades Nasdaq-100 futures (QQQ proxy) intraday only on days chosen by the direction and the volume of the first minutes after the open. It goes with that early direction and holds to the close; the abstract reports 16.8% a year from 2020 to 2026 but a negative Sharpe ratio from 2015 to 2019.
- Model: claude-opus-5-5
- Decision: replicate. The day-selection rule only needs the price direction and volume of the first minutes after the open and an exit at the close, which the engine's intraday mode supports for QQQ as a proxy for Micro Nasdaq-100 futures. Its signal (early price direction filtered by early volume) is different from the main entry's gap-direction opening-range breakout, so it is kept as its own entry rather than rejected.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use 1-minute bars. At the 09:45 decision, use only bars stamped 09:30 to 09:44. For the volume average, use the 20 most recent prior sessions that have a full 09:30-09:44 window. Before 20 prior sessions are available, stay flat. If the 09:30 bar or any bar in the window is missing, take the open of the first available bar in the window and sum the bars that exist. On half-day sessions, the close-1 exit happens one minute before that day's early close. Exit at close-1 even if no position is open (target 0).

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review first15-dir-volume-qqq-marx-2026 --match yes` (or `--match no --note "..."`)
