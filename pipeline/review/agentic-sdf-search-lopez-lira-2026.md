# Agentic Search for the Stochastic Discount Factor from Financial Ratios (`agentic-sdf-search-lopez-lira-2026`)

- Outcome: **not_replicable** on 2026-12-18 (AI-generated, unverified)
- Paper: Automating Asset Pricing Research: An Agentic Search for the SDF (Alejandro Lopez-Lira, Sina Seyfi, Yuehua Tang, 2026). https://doi.org/10.2139/ssrn.7687261
- Found by: ssrn (`doi:10.2139/ssrn.7687261`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: not_replicable. The SDFs are built from firm-level financial ratios (accounting data, plus earnings announcement dates) and fitted on 1979-1989 history. Free daily prices cannot provide either, so no price-only proxy would test the paper's idea.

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
      `python -m pipeline review agentic-sdf-search-lopez-lira-2026 --match yes` (or `--match no --note "..."`)
