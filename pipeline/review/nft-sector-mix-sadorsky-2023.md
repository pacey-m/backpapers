# NFT Coin and US Sector ETF Two-Asset Portfolios (`nft-sector-mix-sadorsky-2023`)

- Outcome: **not_replicable** on 2027-01-02 (AI-generated, unverified)
- Paper: Using US Stock Sectors to Diversify, Hedge, and Provide Safe Havens for NFT Coins (Perry A. Sadorsky, Irene Henriques, 2023). https://doi.org/10.3390/risks11070119
- Found by: openalex (`doi:10.3390/risks11070119`); text used: full text (https://www.mdpi.com/2227-9091/11/7/119/pdf?version=1688035964), read in memory, references and proofs removed (5,674 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: not_replicable. The paper's only portfolios are fixed-weight mixes of one NFT coin and one S&P 500 sector ETF, with Sharpe ratios reported. The engine cannot hold crypto pairs and ETFs in the same universe, so this portfolio cannot be built.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: 0.6, annual return: 0.33, annual vol: None
- Where: Table 5 (ENJ portfolio statistics, full sample), XLC rows, column 0.30 (30% ENJ, 70% XLC): Sharpe ratio 0.60 and annualised mean 0.33. This is the first pair the paper reports, at its highest-Sharpe weight.

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review nft-sector-mix-sadorsky-2023 --match yes` (or `--match no --note "..."`)
