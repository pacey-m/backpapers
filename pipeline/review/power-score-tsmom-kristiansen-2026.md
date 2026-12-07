# Momentum Scoring Model for German Electricity Futures (`power-score-tsmom-kristiansen-2026`)

- Outcome: **not_replicable** on 2026-12-07 (AI-generated, unverified)
- Paper: A Market Scoring Mechanism for Trading of German Electricity Futures (Tarjei Kristiansen, 2026). https://doi.org/10.2139/ssrn.7709758
- Found by: ssrn (`doi:10.2139/ssrn.7709758`); text used: abstract only (no open full text)
- Model: claude-opus-5-5
- Decision: not_replicable. The strategy trades German front-quarter baseload power futures and scores them on momentum and volatility of German power, API2 coal and EU carbon futures. None of these has a free daily Yahoo series or a usable ETF proxy before 2018, so even a rough version cannot be tested.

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
      `python -m pipeline review power-score-tsmom-kristiansen-2026 --match yes` (or `--match no --note "..."`)
