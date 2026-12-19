# Trend-Regime Tactical Allocation for a Balanced Portfolio (`regime-balanced-taa-flint-2019`)

- Outcome: **published** on 2026-12-19 (AI-generated, unverified)
- Paper: Regime-based tactical allocation for equity factors and balanced portfolios (Emlyn James Flint, Florence Chikurunhe, Anthony Seymour, 2019). https://doi.org/10.4314/saaj.v19i1.2
- Found by: openalex (`doi:10.4314/saaj.v19i1.2`); text used: abstract only (open-access PDF unreadable or too short)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. Only the abstract is available. It describes a regime-based tactical allocation across balanced-portfolio asset classes, using technical indicators among other regime signals. I implemented a trend-regime switch on liquid US ETFs as the closest testable version.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use month-end closes (last session of each month). If fewer than 10 month-ends are available, hold the risk-on weights. Weights not allocated stay in cash.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review regime-balanced-taa-flint-2019 --match yes` (or `--match no --note "..."`)
