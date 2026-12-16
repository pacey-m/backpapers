# Free Cash Flow Yield Quintiles in Brazil (`fcf-yield-brazil-franca-2026`)

- Outcome: **not_replicable** on 2026-12-16 (AI-generated, unverified)
- Paper: Free Cash Flow Measurement and Stock Returns in Brazil Preliminary (Luciano França, Luiz Felipe de Araújo Pontes Girão, 2026). https://doi.org/10.2139/ssrn.7785939
- Found by: ssrn (`doi:10.2139/ssrn.7785939`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: not_replicable. The core signal is free cash flow yield, built from reconciled quarterly cash-flow filings of Brazilian firms. No free daily price series can provide that, and the abstract describes a measurement study with no price-only rule.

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
      `python -m pipeline review fcf-yield-brazil-franca-2026 --match yes` (or `--match no --note "..."`)
