# January-Only Holding in Five International Equity Markets (`january-only-intl-etfs-enow-2024`)

- Outcome: **published** on 2026-12-18 (AI-generated, unverified)
- Paper: Revisiting the January effect anomaly: evidence from international stock markets (Samuel Tabot Enow, 2024). https://doi.org/10.20525/ijrbs.v13i4.3273
- Found by: openalex (`doi:10.20525/ijrbs.v13i4.3273`); text used: open-access PDF (https://www.ssbfnet.com/ojs/index.php/ijrbs/article/download/3273/2332), read in memory
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The paper only tests whether January returns differ from other months (F-test and OLS) on five indices, but the implied trade (hold equities during January only) can be run on country ETFs with monthly rebalancing. Missing details are filled in as assumptions.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
On the December month-end decision, buy all five at 0.2. On the January month-end decision, go flat. On any other month-end, keep the current weights (which stay at zero outside January). Month is determined from the decision date.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review january-only-intl-etfs-enow-2024 --match yes` (or `--match no --note "..."`)
