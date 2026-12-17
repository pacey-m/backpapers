# Issuer vs Within-Issuer Components of Corporate Bond Factors (`issuer-decomposed-bond-factors-rossetti-2026`)

- Outcome: **not_replicable** on 2026-12-16 (AI-generated, unverified)
- Paper: Sorting Bonds, Finding Issuers: What Corporate Bond Factors Trade (Giulio Rossetti, 2026). https://doi.org/10.2139/ssrn.7722323
- Found by: ssrn (`doi:10.2139/ssrn.7722323`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: not_replicable. The paper splits characteristic-sorted corporate bond portfolios into issuer-level and within-issuer positions. That needs bond-level holdings, issuer identifiers and bond characteristics (TRACE or similar), which no free daily price series provides. ETF proxies would not reproduce the decomposition.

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
      `python -m pipeline review issuer-decomposed-bond-factors-rossetti-2026 --match yes` (or `--match no --note "..."`)
