# Mean Reversion on Kalshi Event Contracts Held to Resolution (`kalshi-favorite-longshot-bixhili-2026`)

- Outcome: **not_replicable** on 2026-12-29 (AI-generated, unverified)
- Paper: The Efficiency Trap: Measurable Ex Post, Not Capturable Ex Ante A Consolidation Study on 420 Resolved Kalshi Markets (Cristina Bixhili, 2026). https://doi.org/10.2139/ssrn.7727149
- Found by: ssrn (`doi:10.2139/ssrn.7727149`); text used: full text (https://zenodo.org/records/23890357/files/The_Efficiency_Trap_Kalshi_V2.pdf..pdf), read in memory, references and proofs removed (1,110 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: not_replicable. The paper's strategies trade individual Kalshi event contracts and hold them to resolution. Our data has no prediction-market prices or outcomes, and no ETF, currency, crypto or futures proxy reproduces a binary contract.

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
      `python -m pipeline review kalshi-favorite-longshot-bixhili-2026 --match yes` (or `--match no --note "..."`)
