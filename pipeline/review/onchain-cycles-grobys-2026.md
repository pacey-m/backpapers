# Bitcoin Cycle Timing with On-Chain Indicators (`onchain-cycles-grobys-2026`)

- Outcome: **not_replicable** on 2027-01-02 (AI-generated, unverified)
- Paper: Using on-chain data to predict Bitcoin cycles (Klaus Grobys, Sebastian Näsman, Davide Sandretto, 2026). https://doi.org/10.1016/j.ribaf.2026.103486
- Found by: openalex (`doi:10.1016/j.ribaf.2026.103486`); text used: full text (https://osuva.uwasa.fi/server/api/core/bitstreams/6575b90c-6140-44e7-a798-011a1793d134/content), read in memory, references and proofs removed (10,187 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: not_replicable. The paper tests trading rules on Bitcoin, but all three signals (NUPL, MVRV Z-score, CVDD) are built from blockchain data on realized value or coin age. Daily price and volume data cannot reproduce them.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: 0.88, annual return: None, annual vol: 0.52
- Where: Table 1, column NUPL 2 (entry below 0, exit 0.70), Dec 2013 to Apr 2025, before costs. The table gives an annualised log return of 0.46, not a simple annual return. The paper's best rule is MVRV Z-score 3 with a Sharpe ratio of 1.28 (Table 3).

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review onchain-cycles-grobys-2026 --match yes` (or `--match no --note "..."`)
