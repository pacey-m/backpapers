# High-Frequency Market Making with Inventory Risk Metrics (`hf-market-making-risk-metrics-cartea-2013`)

- Outcome: **not_replicable** on 2026-12-23 (AI-generated, unverified)
- Paper: RISK METRICS AND FINE TUNING OF HIGH‐FREQUENCY TRADING STRATEGIES (Álvaro Cartea, Sebastian Jaimungal, 2013). https://doi.org/10.1111/mafi.12023
- Found by: openalex (`doi:10.1111/mafi.12023`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: not_replicable. The paper describes a high-frequency market-making strategy that posts limit orders, manages inventory and adjusts for adverse selection over holding periods of seconds to minutes. It needs limit order book and tick data, which neither the daily closes nor the 1-minute bars of the engine can supply.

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
      `python -m pipeline review hf-market-making-risk-metrics-cartea-2013 --match yes` (or `--match no --note "..."`)
