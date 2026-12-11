# Peer-Relative Cash Profitability (`pr-cash-profitability-celik-2026`)

- Outcome: **not_replicable** on 2026-12-11 (AI-generated, unverified)
- Paper: Peer-Relative Cash Flows and the Cross-Section of Stock Returns (Anil Celik, 2026). https://doi.org/10.2139/ssrn.7734979
- Found by: ssrn (`doi:10.2139/ssrn.7734979`); text used: abstract only (no open full text)
- Model: claude-opus-5-5
- Decision: not_replicable. The core signal is R&D-adjusted operating cash flow scaled by assets or market equity, measured against text-based product-market peers from 10-K filings. It needs Compustat accounting data and filing-text peer networks, which no free daily price series can supply.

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
      `python -m pipeline review pr-cash-profitability-celik-2026 --match yes` (or `--match no --note "..."`)
