# Contrarian Mean Reversion in Kalshi Event Contracts (`kalshi-contract-efficiency-bixhili-2026`)

- Outcome: **not_replicable** on 2026-12-31 (AI-generated, unverified)
- Paper: Contract-level Informational Efficiency in Prediction Markets: Measurable Ex Post, Not Predictable Ex Ante (Cristina Bixhili, 2026). https://doi.org/10.2139/ssrn.7673098
- Found by: ssrn (`doi:10.2139/ssrn.7673098`); text used: full text (https://zenodo.org/records/23817752/files/Contract-Level%20Informational%20Efficiency-2.pdf), read in memory, references and proofs removed (2,574 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: not_replicable. The paper's trading rules act on individual binary Kalshi event contracts, using their daily trade prices, bid/ask quotes, volume and resolution outcomes. None of this is in our data, and no ETF, futures, currency or crypto series is a meaningful proxy for these contracts.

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
      `python -m pipeline review kalshi-contract-efficiency-bixhili-2026 --match yes` (or `--match no --note "..."`)
