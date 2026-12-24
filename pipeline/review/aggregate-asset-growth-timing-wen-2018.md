# Aggregate Asset Growth Market Timing (`aggregate-asset-growth-timing-wen-2018`)

- Outcome: **not_replicable** on 2026-12-23 (AI-generated, unverified)
- Paper: Asset Growth and Stock Market Returns: A Time-Series Analysis (Quan Wen, 2018). https://doi.org/10.1093/rof/rfy018
- Found by: openalex (`doi:10.1093/rof/rfy018`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: not_replicable. The core signal is aggregate asset growth, built from firm-level balance-sheet total assets. No free daily price series carries it, and a price-only stand-in would be a different signal. Only the abstract was available.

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
      `python -m pipeline review aggregate-asset-growth-timing-wen-2018 --match yes` (or `--match no --note "..."`)
