# Disclosed 10-K Links and News Knowledge Graph for Stock Comovement (`disclosed-link-graph-comovement-mehta-2026`)

- Outcome: **not_replicable** on 2026-12-18 (AI-generated, unverified)
- Paper: Disclosed Links and Stock Comovement: Evidence from a Knowledge Graph of S&P 500 Filings and News (Aaryen Milan Mehta, Tejas Girhe, Venkata Sreenivaas Lingam, 2026). https://doi.org/10.2139/ssrn.7729739
- Found by: ssrn (`doi:10.2139/ssrn.7729739`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: not_replicable. The core signal is the set of firm-to-firm links from 10-K relationships extracted by a language model and from GDELT news co-mentions, which free daily prices cannot provide. The paper also finds that trading on the links earns no significant alpha.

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
      `python -m pipeline review disclosed-link-graph-comovement-mehta-2026 --match yes` (or `--match no --note "..."`)
