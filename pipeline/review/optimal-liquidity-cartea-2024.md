# Optimal Liquidity Provision in a Concentrated-Liquidity Pool (`optimal-liquidity-cartea-2024`)

- Outcome: **not_replicable** on 2027-01-01 (AI-generated, unverified)
- Paper: Decentralized Finance and Automated Market Making: Predictable Loss and Optimal Liquidity Provision (Álvaro Cartea, Fayçal Drissi, Marcello Monga, 2024). https://doi.org/10.1137/23m1602103
- Found by: openalex (`doi:10.1137/23m1602103`); text used: full text (https://arxiv.org/html/2309.08431), read in memory, references and proofs removed (7,986 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: not_replicable. The paper states and tests a liquidity-provision strategy on the Uniswap v3 ETH/USDC pool, but its range width and most of its return come from swap-level pool data (fee income, active depth, traded rates). The engine has only prices and cannot model a fee-earning liquidity position.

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
