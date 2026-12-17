# Implied Cost of Equity Risk and Non-Risk Components (`ice-risk-nonrisk-split-rijken-2026`)

- Outcome: **not_replicable** on 2026-12-17 (AI-generated, unverified)
- Paper: Risk Pricing and Non-Risk Pricing in Implied Cost of Equity Estimates (Herbert. A. Rijken, 2026). https://doi.org/10.2139/ssrn.7754160
- Found by: ssrn (`doi:10.2139/ssrn.7754160`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: not_replicable. The signal is a monthly implied cost of equity split into risk and non-risk components, and building it needs analyst earnings forecasts and accounting data, which free daily prices cannot supply. Only the abstract was available.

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
      `python -m pipeline review ice-risk-nonrisk-split-rijken-2026 --match yes` (or `--match no --note "..."`)
