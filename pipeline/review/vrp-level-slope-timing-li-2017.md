# VRP Level and Term-Structure Slope Timing of SPY (`vrp-level-slope-timing-li-2017`)

- Outcome: **published** on 2026-12-22 (AI-generated, unverified)
- Paper: The Variance Risk Premium: Components, Term Structures, and Stock Return Predictability (Junye Li, Gabriele Zinna, 2017). https://doi.org/10.1080/07350015.2016.1191502
- Found by: openalex (`doi:10.1080/07350015.2016.1191502`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. Only the abstract was available. It says the level and slope of the variance risk premium (VRP) predict short-run equity returns, which can be proxied with VIX, VIX3M and SPY prices. I built a simple long-or-flat SPY timing rule from that.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Align the three series on common dates. Sample VRP at weekly decision dates for the median. If ^VIX3M has gaps, forward-fill by at most 3 days, otherwise hold cash. Weights for the ^ tickers must be 0.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review vrp-level-slope-timing-li-2017 --match yes` (or `--match no --note "..."`)
