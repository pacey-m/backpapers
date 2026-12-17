# Industry-Neutral Long US-Staffed / Short Offshore-Staffed Firms (`offshore-workforce-ls-liew-2026`)

- Outcome: **not_replicable** on 2026-12-16 (AI-generated, unverified)
- Paper: Large US-Staffed Firms Outperformed Their Offshore-Staffed Peers: Workforce Location and Stock Returns (Jim Liew, Katherine Liew, 2026). https://doi.org/10.2139/ssrn.7682627
- Found by: ssrn (`doi:10.2139/ssrn.7682627`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: not_replicable. The signal is the share of a firm's workforce located offshore (OFF), built from 10-K headcounts and Form 5500 pension filings. No free daily price series can provide or approximate that, so the strategy is listed for reference only.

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
      `python -m pipeline review offshore-workforce-ls-liew-2026 --match yes` (or `--match no --note "..."`)
