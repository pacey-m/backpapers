# Non-linear Capital Structure Dynamics (`nonlinear-capital-structure-botta-2022`)

- Outcome: **not_replicable** on 2026-12-24 (AI-generated, unverified)
- Paper: Non‐linear capital structure dynamics (Marco Botta, Luca Vittorio Angelo Colombo, 2022). https://doi.org/10.1111/jbfa.12596
- Found by: openalex (`doi:10.1111/jbfa.12596`); text used: abstract only (open-access PDF: HTTP 403 for https://onlinelibrary.wiley.com/doi/pdfdirect/10.1111/jbfa.12596)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: not_replicable. The paper is an empirical corporate finance study of firm debt-to-equity ratios and speed of adjustment across 52 countries. It needs firm-level accounting data and country institutional variables and describes no trading rule, so no tradable signal can be derived from free price data.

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
      `python -m pipeline review nonlinear-capital-structure-botta-2022 --match yes` (or `--match no --note "..."`)
