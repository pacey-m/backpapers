# Bitcoin Oscillators Built from On-Chain Valuation Ratios (`onchain-oscillators-yang-2022`)

- Outcome: **not_replicable** on 2027-01-02 (AI-generated, unverified)
- Paper: Using Crypto-Asset Pricing Methods to Build Technical Oscillators for Short-Term Bitcoin Trading (Zixiu Yang, Dean Fantazzini, 2022). https://doi.org/10.3390/info13120560
- Found by: openalex (`doi:10.3390/info13120560`); text used: full text (https://www.mdpi.com/2078-2489/13/12/560/pdf?version=1669973063), read in memory, references and proofs removed (12,105 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: not_replicable. The paper tests seven Bitcoin trading oscillators, but each needs on-chain series (transaction value, realized value, active addresses, hash rate or transfer volumes) that free daily Yahoo price and volume data do not provide. Putting Yahoo trading volume or price in their place would create a different signal.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: 0.31, annual return: None, annual vol: None
- Where: Table 4, NVTS strategy (the first oscillator defined), Ann.Sharpe column, full sample August 2011 to March 2022, 5%/95% quantile thresholds. The other oscillators range from 0.12 (VOLT) to 0.55 (INET).

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review onchain-oscillators-yang-2022 --match yes` (or `--match no --note "..."`)
