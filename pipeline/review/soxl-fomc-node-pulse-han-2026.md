# SOXL FOMC-Day Node-Pulse Limit-Buy Trade (`soxl-fomc-node-pulse-han-2026`)

- Outcome: **not_replicable** on 2026-12-17 (AI-generated, unverified)
- Paper: SOXL · Dec 09 FOMC Node-Pulse Trade (韩英善, 2026). https://doi.org/10.5281/zenodo.25029890
- Found by: openalex (`doi:10.5281/zenodo.25029890`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: not_replicable. The note records a single discretionary SOXL trade held for 28 seconds, chosen by historical analog matching, 5-minute path comparison and pre-market microstructure, with a pre-placed limit order. This cannot be reproduced with daily or 1-minute bars, and no systematic rule is given.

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
      `python -m pipeline review soxl-fomc-node-pulse-han-2026 --match yes` (or `--match no --note "..."`)
