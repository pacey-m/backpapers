# Limit Order Execution Strategy Enhanced by Order Book Volume Imbalance (`lob-imbalance-lo-control-cartea-2018`)

- Outcome: **not_replicable** on 2026-12-23 (AI-generated, unverified)
- Paper: Enhancing trading strategies with order book signals (Álvaro Cartea, Ryan Donnelly, Sebastian Jaimungal, 2018). https://doi.org/10.1080/1350486x.2018.1434009
- Found by: openalex (`doi:10.1080/1350486x.2018.1434009`); text used: abstract only (open-access PDF: HTTP 403 for https://ora.ox.ac.uk/objects/uuid:006addde-3a03-4d75-89c1-04b59026e1c0/files/me4008e0ecca779b45d59231ebca3e69c)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: not_replicable. The core signal is the volume imbalance in the Nasdaq limit order book, and the strategy executes with limit orders in a stochastic-control model calibrated on tick-level data. Free daily or 1-minute price bars contain neither the order book nor the limit-order fills.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review lob-imbalance-lo-control-cartea-2018 --match yes` (or `--match no --note "..."`)
