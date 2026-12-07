# Alternative-Data Catalyst Signals in a Cash-Funded Portable-Alpha Core (`altdata-catalyst-portable-alpha-starling-2026`)

- Outcome: **not_replicable** on 2026-12-07 (AI-generated, unverified)
- Paper: Six-Factor Residual Attribution, Purged Walk-Forward Validation & Volatility-Parity Risk Governance (Starling Quantitative Research, 2026). https://doi.org/10.5281/zenodo.24222815
- Found by: openalex (`doi:10.5281/zenodo.24222815`); text used: abstract only (no open full text)
- Model: claude-opus-5-5
- Decision: not_replicable. The core strategy trades event signals produced by proprietary alternative-data agents on SEC-filer stocks (CIK-level catalysts), so it cannot be computed from free daily prices. The residualization, walk-forward and risk layers only evaluate or wrap those signals.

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
      `python -m pipeline review altdata-catalyst-portable-alpha-starling-2026 --match yes` (or `--match no --note "..."`)
