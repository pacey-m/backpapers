# 10:00 Range Retest on the Nasdaq-100 (QQQ) (`range-retest-1000-qqq-syed-2026`)

- Outcome: **published** on 2026-12-12 (AI-generated, unverified)
- Paper: The 10:00 Range Retest: An Original Intraday NAS100 Strategy - Definition and Quantitative Evaluation (Abdul Rasheed Syed, 2026). https://doi.org/10.5281/zenodo.24435864
- Found by: openalex (`doi:10.5281/zenodo.24435864`); text used: abstract only (no open full text)
- Model: claude-opus-5-5
- Decision: replicate. The rule (10:00-10:30 range, first close outside it, entry on the retest of the broken edge, stop and target, flat by the close) needs only intraday price bars. It can be tested on QQQ as a liquid stand-in for the NAS100 CFD with the engine's intraday mode. Stop placement and the target are discretionary in the paper and are replaced here by fixed rules.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Keep per-day state: H, L, M, direction, break bar time, entered flag and done flag. Reset all of it at the first decision time of each session. Build the range only from bars timestamped 10:00-10:25 (the bar starts), which together cover 10:00-10:30; check how bars are labelled (start versus end time) and adjust so that exactly the 10:00-10:30 window is used. The bar that triggers the break cannot also trigger the entry; the retest must come on a later bar. If the entry fill price leaves R <= 0, for example a long filled at or below M, exit at the next decision time. Use the engine's recorded entry price for R and the target. Return 'no change' when nothing happens. On half-day sessions, close-1 still flattens the position.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review range-retest-1000-qqq-syed-2026 --match yes` (or `--match no --note "..."`)
