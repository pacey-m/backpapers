# CDS Spillover-Based Stock Momentum (`cds-spillover-momentum-chang-2026`)

- Outcome: **not_replicable** on 2026-12-18 (AI-generated, unverified)
- Paper: CDS information spillover and stock momentum (Jung-Hsien Chang, Feng‐Tse Tsai, 2026). https://doi.org/10.1080/13504851.2026.2776259
- Found by: openalex (`doi:10.1080/13504851.2026.2776259`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: not_replicable. The core signal is a signed directional spillover index computed from firm-level CDS spreads, which no free daily price series provides, and the full text is unavailable. Equity prices alone cannot reproduce it.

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
      `python -m pipeline review cds-spillover-momentum-chang-2026 --match yes` (or `--match no --note "..."`)
