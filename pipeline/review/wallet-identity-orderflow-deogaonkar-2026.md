# Wallet Identity Order Flow Forecast on Polymarket (`wallet-identity-orderflow-deogaonkar-2026`)

- Outcome: **not_replicable** on 2026-12-23 (AI-generated, unverified)
- Paper: Do Wallet Identities Forecast Order Flow? Pre-Registered Evidence from Polymarket (Rohan Deogaonkar, 2026). https://doi.org/10.5281/zenodo.25482195
- Found by: openalex (`doi:10.5281/zenodo.25482195`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: not_replicable. The strategy needs wallet-level fill records from Polymarket (on-chain order flow with wallet identities), which no free daily price series can approximate.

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
      `python -m pipeline review wallet-identity-orderflow-deogaonkar-2026 --match yes` (or `--match no --note "..."`)
