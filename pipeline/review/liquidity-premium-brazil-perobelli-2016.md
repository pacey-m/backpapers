# Market Liquidity Premium in Brazilian Shares (`liquidity-premium-brazil-perobelli-2016`)

- Outcome: **not_replicable** on 2026-12-24 (AI-generated, unverified)
- Paper: Return and Liquidity Relationships on Market and Accounting Levels in Brazil (Fernanda Finotti Cordeiro Perobelli, Rubéns Famá, Luiz Claudio Sacramento, 2016). https://doi.org/10.1590/1808-057x201601530
- Found by: openalex (`doi:10.1590/1808-057x201601530`); text used: abstract only (open-access PDF: HTTP 403 for https://www.scielo.br/pdf/rcf/v27n71/1808-057X-rcf-27-71-00259.pdf)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: not_replicable. The paper is an empirical study of how liquidity relates to returns in Brazilian shares. Its core signals are trading activity (market liquidity) and balance-sheet liquidity (accounting data), and neither can be derived from adjusted daily closes. The engine also has no Brazilian single-stock universe.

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
      `python -m pipeline review liquidity-premium-brazil-perobelli-2016 --match yes` (or `--match no --note "..."`)
