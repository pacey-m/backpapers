# Sovereign CDS Network Centrality Currency Long-Short (`sovereign-cds-network-fx-yang-2023`)

- Outcome: **not_replicable** on 2026-12-18 (AI-generated, unverified)
- Paper: Sovereign default network and currency risk premia (Lu Yang, Lei Yang, Xue Cui, 2023). https://doi.org/10.1186/s40854-023-00485-3
- Found by: openalex (`doi:10.1186/s40854-023-00485-3`); text used: open-access PDF (https://jfin-swufe.springeropen.com/counter/pdf/10.1186/s40854-023-00485-3), read in memory
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: not_replicable. The sorting signal is closeness centrality of a network built from a LASSO VAR on daily 5-year sovereign CDS returns for 41 countries. No free daily price series carries those CDS data, and G10 currency prices alone cannot reproduce the signal.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: 0.172, annual return: 0.0211, annual vol: None
- Where: Table 8, Panel A (closeness centrality sort, full sample, 1-month formation and holding, portfolio 5 minus portfolio 1, return 211 bp with Sharpe 0.172). Returns are as reported by the paper; the Sharpe figure is as stated.

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review sovereign-cds-network-fx-yang-2023 --match yes` (or `--match no --note "..."`)
