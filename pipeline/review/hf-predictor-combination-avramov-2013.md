# Hedge Fund Selection by Combined Return Forecasts (`hf-predictor-combination-avramov-2013`)

- Outcome: **not_replicable** on 2026-12-24 (AI-generated, unverified)
- Paper: Hedge Fund Return Predictability Under the Magnifying Glass (Doron Avramov, Laurent Barras, Robert L. Kosowski, 2013). https://doi.org/10.1017/s0022109013000422
- Found by: openalex (`doi:10.1017/s0022109013000422`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: not_replicable. The strategy forecasts individual hedge fund returns from fund-level data (monthly fund return histories and macro predictors) and picks funds on that basis. Funds cannot be traded through free daily Yahoo prices, and no ETF proxy captures the signal.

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
      `python -m pipeline review hf-predictor-combination-avramov-2013 --match yes` (or `--match no --note "..."`)
