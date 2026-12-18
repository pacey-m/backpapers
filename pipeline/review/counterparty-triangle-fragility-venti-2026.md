# Counterparty Network Triangle-Count Fragility Index (`counterparty-triangle-fragility-venti-2026`)

- Outcome: **not_replicable** on 2026-12-18 (AI-generated, unverified)
- Paper: Beyond Diversification: Topological Analysis of Hidden Counterparty Dependencies in Private Portfolios (David Martin Venti, 2026). https://doi.org/10.3905/jwm.2026.038
- Found by: openalex (`doi:10.3905/jwm.2026.038`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: not_replicable. The paper is a graph-theoretic diagnostic of counterparty networks (funds, prime brokers, custodians) in private portfolios; it has no trading signal and needs relationship data that no free price series provides.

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
      `python -m pipeline review counterparty-triangle-fragility-venti-2026 --match yes` (or `--match no --note "..."`)
