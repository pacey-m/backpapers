# Revaluation Alpha: Factor Allocation on Structural Returns (`revaluation-alpha-arnott-2026`)

- Outcome: **not_replicable** on 2026-12-08 (AI-generated, unverified)
- Paper: Revaluation Alpha (Robert D. mname Arnott, Sina Ehsani, Campbell R. Harvey, Omid Shakernia, 2026). https://doi.org/10.1080/0015198x.2026.2756228
- Found by: openalex (`doi:10.1080/0015198x.2026.2756228`); text used: abstract only (open-access PDF: HTTP 403 for https://www.tandfonline.com/doi/pdf/10.1080/0015198X.2026.2756228?needAccess=true)
- Model: claude-opus-5-5
- Decision: not_replicable. The paper allocates across equity factors using each factor's structural return, which is its total return minus the part caused by changes in its valuation ratio. Computing that split needs the factor portfolios' fundamentals (book value, earnings, dividends) over time, and adjusted daily prices cannot supply it, even approximately.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review revaluation-alpha-arnott-2026 --match yes` (or `--match no --note "..."`)
