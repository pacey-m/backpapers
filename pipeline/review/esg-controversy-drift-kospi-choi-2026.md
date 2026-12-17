# Post-ESG-Controversy Drift in KOSPI Stocks (`esg-controversy-drift-kospi-choi-2026`)

- Outcome: **not_replicable** on 2026-12-17 (AI-generated, unverified)
- Paper: How Do Investors Respond to ESG Controversies? Evidence from Korea's Investor-Type Flows and National Pension Fund (Seo Y Choi, 2026). https://doi.org/10.2139/ssrn.7776658
- Found by: ssrn (`doi:10.2139/ssrn.7776658`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: not_replicable. The strategy-like signal is a KOSPI firm's ESG controversy event, taken from S&P Global's Media and Stakeholder Analysis. It also relies on investor-type flow data. No free daily price series carries either, and KOSPI single stocks are outside the engine's universe.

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
      `python -m pipeline review esg-controversy-drift-kospi-choi-2026 --match yes` (or `--match no --note "..."`)
