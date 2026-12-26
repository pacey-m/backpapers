# Liquidity-Adjusted CVaR Portfolio of Bitcoin, Stocks and Treasuries (`lacvar-hybrid-bibi-2026`)

- Outcome: **published** on 2026-12-26 (AI-generated, unverified)
- Paper: On-Chain Contagion Intelligence for Hybrid Portfolio Construction: A Temporal Heterogeneous Graph Transformer with Decision-Focused, Liquidity-Adjusted CVaR Optimization across Tokenized and Traditional Assets (Faiza Bibi, Muhammad Usman Malik, Muhammad Maroof Ajmal, Noheed Khan, 2026). https://doi.org/10.62270/jimrs.v7i4.16
- Found by: openalex (`doi:10.62270/jimrs.v7i4.16`); text used: abstract only (no open full text)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper's graph neural network and on-chain liquidity input cannot be reproduced, but its underlying idea, a liquidity-adjusted CVaR-limited portfolio mixing crypto and traditional assets, can be tested with daily prices. It is a loose proxy built from the abstract only.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
A grid search is enough: build the candidate matrix once (integer steps of 5% to avoid floating-point errors in the sum constraint), then compute scenarios @ weights.T with numpy and np.sort along the scenario axis. Drop rows with any missing price before taking the last 525. Use a small tolerance (1e-12) on the 5% limit and on ties. Return all-zero weights when history is insufficient.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review lacvar-hybrid-bibi-2026 --match yes` (or `--match no --note "..."`)
