# FHAT Scenario-Based SOXL/ESYN Second-Level Scalping (`fhat-soxl-esyn-scalp-han-2026`)

- Outcome: **not_replicable** on 2026-12-18 (AI-generated, unverified)
- Paper: FHAT Technical Note 087: Trapped Dec 14? No - If Prepared Well in Advance (韩英善, 2026). https://doi.org/10.5281/zenodo.25215543
- Found by: openalex (`doi:10.5281/zenodo.25215543`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: not_replicable. The note is an anecdotal review of two discretionary trades held 2 and 26 seconds, guided by analogs, pivot levels and a Money Flow Ratio; it needs tick-level data and states no systematic rule the 1-minute engine could test.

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
      `python -m pipeline review fhat-soxl-esyn-scalp-han-2026 --match yes` (or `--match no --note "..."`)
