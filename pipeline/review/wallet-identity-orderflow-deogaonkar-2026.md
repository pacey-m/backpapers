# Following Selected Polymarket Wallets (with a Wallet-Level Order Flow Forecast) (`wallet-identity-orderflow-deogaonkar-2026`)

- Outcome: **not_replicable** on 2026-12-29 (AI-generated, unverified)
- Paper: Do Wallet Identities Forecast Order Flow? Pre-Registered Evidence from Polymarket (Rohan Deogaonkar, 2026). https://doi.org/10.5281/zenodo.25482195
- Found by: openalex (`doi:10.5281/zenodo.25482195`); text used: full text (https://zenodo.org/records/25482196/files/main.pdf), read in memory, references and proofs removed (4,365 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: not_replicable. The paper's only trading rule copies selected Polymarket wallets' buys within a minute, and its main exercise is a wallet-level flow forecast that is never traded. Both need wallet-identified fills and Polymarket contract prices, which our data does not hold.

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
      `python -m pipeline review wallet-identity-orderflow-deogaonkar-2026 --match yes` (or `--match no --note "..."`)
