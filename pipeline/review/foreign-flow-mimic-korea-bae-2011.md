# Mimicking Foreign Investor Trades in Korean Stocks (`foreign-flow-mimic-korea-bae-2011`)

- Outcome: **not_replicable** on 2026-12-22 (AI-generated, unverified)
- Paper: Trading Behavior, Performance, and Stock Preference of Foreigners, Local Institutions, and Individual Investors: Evidence from the Korean Stock Market* (Sung C. Bae, Jae Hoon Min, Sunbong Jung, 2011). https://doi.org/10.1111/j.2041-6156.2011.01037.x
- Found by: openalex (`doi:10.1111/j.2041-6156.2011.01037.x`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: not_replicable. The paper's strategy mimics foreign investors' net buying and selling in Korean stocks, which needs investor-category trading data by stock. No free daily price series carries it, and the abstract gives no price-only trading rule.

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
      `python -m pipeline review foreign-flow-mimic-korea-bae-2011 --match yes` (or `--match no --note "..."`)
