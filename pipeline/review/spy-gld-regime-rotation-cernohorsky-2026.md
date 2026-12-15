# Regime-Aware SPY/GLD Rotation (`spy-gld-regime-rotation-cernohorsky-2026`)

- Outcome: **published** on 2026-12-15 (AI-generated, unverified)
- Paper: U.S. equities and gold: A portfolio performance analysis across economic cycles (Adam Černohorský, Petr Budinský, 2026). https://doi.org/10.15240/tul/001/2026-5-012
- Found by: openalex (`doi:10.15240/tul/001/2026-5-012`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The paper is descriptive, but its conclusion calls for regime-aware allocation between equities and gold. I implemented that as a simple trend-regime rotation between SPY and GLD, working from the abstract only.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use 200 sessions of closes ending on the decision date. If fewer than 200 observations are available, return all-zero weights. Weights are never negative.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review spy-gld-regime-rotation-cernohorsky-2026 --match yes` (or `--match no --note "..."`)
