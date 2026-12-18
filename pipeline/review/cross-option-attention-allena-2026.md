# Cross-Option Attention Models for Option Return Forecasting (`cross-option-attention-allena-2026`)

- Outcome: **not_replicable** on 2026-12-18 (AI-generated, unverified)
- Paper: It Pays to Pay Attention: Cross-Option Attention Models for Forecasting Option Returns * (Rohit Allena, Hitesh Doshi, Kris Jacobs, 2026). https://doi.org/10.2139/ssrn.7736458
- Found by: ssrn (`doi:10.2139/ssrn.7736458`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: not_replicable. The core signal is a cross-option attention model trained on option-level characteristics (implied volatility, vega, moneyness) across many firms, which free daily price data cannot supply even approximately.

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
      `python -m pipeline review cross-option-attention-allena-2026 --match yes` (or `--match no --note "..."`)
