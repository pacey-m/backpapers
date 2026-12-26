# Bottom-Up Deep-Learning Forecast of the Equity Risk Premium (`aggregated-erp-azevedo-2026`)

- Outcome: **not_replicable** on 2026-12-26 (AI-generated, unverified)
- Paper: The Aggregated Equity Risk Premium (Vitor Azevedo, Christoph Riedersberger, Mihail Velikov, 2026). https://doi.org/10.1287/mnsc.2025.01613
- Found by: openalex (`doi:10.1287/mnsc.2025.01613`); text used: abstract only (no open full text)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: not_replicable. The market-timing signal averages neural-network forecasts of individual stock returns built from many firm-level characteristics and macroeconomic variables. Free daily prices cannot reproduce these inputs or the long training history, even approximately.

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
      `python -m pipeline review aggregated-erp-azevedo-2026 --match yes` (or `--match no --note "..."`)
