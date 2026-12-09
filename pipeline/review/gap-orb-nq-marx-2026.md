# Opening Gap Direction with Opening-Range Breakout on the Nasdaq-100 (`gap-orb-nq-marx-2026`)

- Outcome: **published** on 2026-12-09 (AI-generated, unverified)
- Paper: The Opening Gap and Intraday Breakouts in Nasdaq-100 Futures: Day Selection, Replication and Data Quality (Ludwig J. Marx, 2026). https://doi.org/10.2139/ssrn.7740185
- Found by: ssrn (`doi:10.2139/ssrn.7740185`); text used: abstract only (no open full text)
- Model: claude-opus-5-5
- Decision: replicate. The core rule (trade an opening-range breakout in the direction of the overnight gap and hold to the close) needs only intraday prices of the Nasdaq-100, which the engine supports through QQQ 1-minute bars. Details missing from the abstract are filled with standard choices and documented.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use the previous session's regular-hours 16:00 close as the reference for the gap; skip the first day in the data, which has no prior close. The opening range is fixed at 09:45, from the bars stamped 09:30, 09:35 and 09:40. Keep a per-day state with the direction, the range, and whether a trade has already happened, and reset it each session. On half-day sessions the close is earlier: exit at that session's 'close-1' and do not enter in the last 10 minutes before it. Return 'no change' at decision times when nothing happens. Strict inequalities apply for the breakout (close > range high, close < range low).

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review gap-orb-nq-marx-2026 --match yes` (or `--match no --note "..."`)
