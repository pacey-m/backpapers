# Credit-Implied Risk Premium Forecasting EUR/USD (`credit-implied-premium-eurusd-della-corte-2023`)

- Outcome: **not_replicable** on 2026-12-18 (AI-generated, unverified)
- Paper: A Credit-Based Theory of the Currency Risk Premium (Pasquale Della Corte, Alexandre Jeanneret, Ella Patelli, 2023). https://doi.org/10.1016/j.jfineco.2023.06.002
- Found by: openalex (`doi:10.1016/j.jfineco.2023.06.002`); text used: abstract only (open-access PDF unreadable or too short)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: not_replicable. The core predictor is the price gap between USD-denominated and EUR-denominated sovereign CDS for Eurozone countries. No free daily price series carries this, so the signal cannot be built even approximately.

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
      `python -m pipeline review credit-implied-premium-eurusd-della-corte-2023 --match yes` (or `--match no --note "..."`)
