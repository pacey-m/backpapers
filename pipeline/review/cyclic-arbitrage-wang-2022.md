# Cyclic Arbitrage across Uniswap V2 Liquidity Pools (`cyclic-arbitrage-wang-2022`)

- Outcome: **not_replicable** on 2027-01-02 (AI-generated, unverified)
- Paper: Cyclic Arbitrage in Decentralized Exchanges (Ye Wang, Yan Chen, Haotian Wu, Liyi Zhou, Shuiguang Deng, Roger Wattenhofer, 2022). https://arxiv.org/abs/2105.02784
- Found by: arxiv (`arxiv:2105.02784`); text used: full text (https://arxiv.org/html/2105.02784), read in memory, references and proofs removed (8,300 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: not_replicable. The paper defines a cyclic arbitrage strategy (profitability condition and optimal trade size) and measures what it could have earned on Uniswap V2, but the signal is the block-by-block reserves of on-chain liquidity pools, which our data do not include.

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
      `python -m pipeline review cyclic-arbitrage-wang-2022 --match yes` (or `--match no --note "..."`)
