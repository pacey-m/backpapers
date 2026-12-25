# Hedging ESG Stocks with Green Cryptocurrencies (`esg-green-crypto-hedge-alharbi-2025`)

- Outcome: **not_replicable** on 2026-12-25 (AI-generated, unverified)
- Paper: Sailing towards sustainability: Connectedness between ESG stocks and green cryptocurrencies (Samar S. Alharbi, Muhammad Naveed, Shoaib Ali, Faten Moussa, 2025). https://doi.org/10.1016/j.iref.2025.103848
- Found by: openalex (`doi:10.1016/j.iref.2025.103848`); text used: abstract only (no open full text)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: not_replicable. The paper's tradable implication is hedging and weighting ESG stocks against green cryptocurrencies in one portfolio. The engine cannot hold or read stocks and crypto pairs together, and no listed stock or ETF can stand in for green coins.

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
      `python -m pipeline review esg-green-crypto-hedge-alharbi-2025 --match yes` (or `--match no --note "..."`)
