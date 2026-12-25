# Optimal Liquidity Provision in Concentrated-Liquidity Market Makers (`optimal-liquidity-cartea-2024`)

- Outcome: **not_replicable** on 2026-12-25 (AI-generated, unverified)
- Paper: Decentralized Finance and Automated Market Making: Predictable Loss and Optimal Liquidity Provision (Álvaro Cartea, Fayçal Drissi, Marcello Monga, 2024). https://doi.org/10.1137/23m1602103
- Found by: openalex (`doi:10.1137/23m1602103`); text used: abstract only (open-access PDF: HTTP 403 for https://ora.ox.ac.uk/objects/uuid:c187de5c-b8de-4d5e-99b3-922866c5eb27/files/s9s161858z)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: not_replicable. The strategy earns trading fees by supplying liquidity in a Uniswap v3 pool, and its range depends on pool fee income and gas costs. No free daily price series carries these, and the engine cannot hold a liquidity-range position.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review optimal-liquidity-cartea-2024 --match yes` (or `--match no --note "..."`)
