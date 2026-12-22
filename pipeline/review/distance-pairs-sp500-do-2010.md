# Simple Distance Pairs Trading, S&P 500 Members (`distance-pairs-sp500-do-2010`)

- Outcome: **published** on 2026-12-21 (AI-generated, unverified)
- Paper: Does Simple Pairs Trading Still Work? (Binh Do, Robert W. Faff, 2010). https://doi.org/10.2469/faj.v66.n4.1
- Found by: openalex (`doi:10.2469/faj.v66.n4.1`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract describes the classic distance-method pairs trading strategy, which can be built from daily closes of S&P 500 members. Unstated details are filled with the standard Gatev-Goetzmann-Rouwenhorst choices.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Pairs are formed only on the first session of Jan/Jul, from the prior 252 sessions. State (pairs, formation std, period start) can be recomputed statelessly from the date, since the period start and the formation window are determined by the calendar. Use entry info provided by the engine to know which pairs are open, or recompute the position from the spread path since period start (open at first day abs(spread) exceeds 2 std, close at first sign change after that). Vectorise the SSD calculation (about 500x500 matrix with numpy).

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review distance-pairs-sp500-do-2010 --match yes` (or `--match no --note "..."`)
