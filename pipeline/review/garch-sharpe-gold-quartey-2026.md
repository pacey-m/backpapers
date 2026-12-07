# GARCH Mean-to-Volatility Threshold Rule on Gold (`garch-sharpe-gold-quartey-2026`)

- Outcome: **published** on 2026-12-07 (AI-generated, unverified)
- Paper: Volatility dynamics and regime switching in Ghanaian gold returns: Evidence from GARCH, GJR-GARCH and time-varying-transition-probability models (Joyce Ama Quartey, Reindolph Osei- Anim, Stephen Banahene, 2026). https://doi.org/10.18488/62.v13i1.5370
- Found by: openalex (`doi:10.18488/62.v13i1.5370`); text used: open-access PDF (https://archive.conscientiabeam.com/index.php/62/article/download/5370/9644), read in memory
- Model: claude-opus-5-5
- Decision: replicate. The paper is mostly about volatility modelling, but it does test a trading rule: go long or short gold when the forecast mean divided by the GARCH volatility forecast crosses ±0.05. That rule only needs daily gold prices, so it can be tested on GLD as a loose proxy for the cedi gold price.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: The paper reports only cumulative dollar profits for a 100-ounce position over 21 out-of-sample days (Table 7), with no Sharpe ratio.

## Notes from extraction to coding
Use numpy only. Vectorise the GARCH recursion across all grid pairs: loop over the 500 time steps and update an array of h values, one entry per (alpha, beta) pair. Floor h at 1e-8. Returns are in percent units, so the 0.05 threshold is unit-free because both delta and sqrt(h) are in percent. If any price is missing in the window, hold no position. Return the target weight every day; it is fine to return the same weight when nothing changes.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review garch-sharpe-gold-quartey-2026 --match yes` (or `--match no --note "..."`)
