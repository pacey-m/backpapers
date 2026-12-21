# Securitized vs Direct Real Estate Cointegration Error Correction (`reit-ncreif-coint-oikarinen-2011`)

- Outcome: **not_replicable** on 2026-12-21 (AI-generated, unverified)
- Paper: The Long - Run Dynamics between Direct and Securitized Real Estate (Elias Oikarinen, Martin Edward Ralph Hoesli, Camilo Serrano, 2011). https://doi.org/10.1080/10835547.2011.12091299
- Found by: openalex (`doi:10.1080/10835547.2011.12091299`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: not_replicable. The paper's core signal is the deviation between the NAREIT and NCREIF total-return indices. NCREIF is an appraisal-based direct real estate index with no free daily price series, and no Yahoo ticker approximates it. The abstract gives no trading rule beyond the cointegration finding.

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
      `python -m pipeline review reit-ncreif-coint-oikarinen-2011 --match yes` (or `--match no --note "..."`)
