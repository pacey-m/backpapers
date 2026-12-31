# Buying Forced-Selling Flushes After a Low-Volatility Lull (`lull-break-warehousing-slater-2026`)

- Outcome: **not_replicable** on 2026-12-31 (AI-generated, unverified)
- Paper: The Liquidity Tax and the Market Uncertainty Principle: Expectation Transmission, Synthetic Paper-to-Physical Dominance, Low-Volatility Lull Amplification, and Institutional Desk Protocols (Matt Slater, 2026). https://doi.org/10.5281/zenodo.25704126
- Found by: openalex (`doi:10.5281/zenodo.25704126`); text used: full text (https://zenodo.org/records/25704127/files/The%20Liquidity%20Tax%20and%20the%20Market%20Uncertainty%20PrincipleFINAL291223858.pdf), read in memory, references and proofs removed (5,251 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: not_replicable. The paper's trading protocols buy forced-selling dislocations with limit bids set from each asset's intrinsic value, solvency-failure probability and loss severity, paired with option hedges. Those inputs need audited filings, options data and an undisclosed sizing model, and the paper argues against a price-only version.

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
      `python -m pipeline review lull-break-warehousing-slater-2026 --match yes` (or `--match no --note "..."`)
