# Accrual Anomaly with Short-Sale Constraints and Return Asymmetry (`accrual-short-arbitrage-hirshleifer-2011`)

- Outcome: **not_replicable** on 2026-12-22 (AI-generated, unverified)
- Paper: Short Arbitrage, Return Asymmetry, and the Accrual Anomaly (David A. Hirshleifer, Siew Hong Teoh, Jeff Jiewei Yu, 2011). https://doi.org/10.1093/rfs/hhr012
- Found by: openalex (`doi:10.1093/rfs/hhr012`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: not_replicable. The core signal is firm-level accruals (earnings minus cash flow), which comes from accounting statements. Short-interest and institutional-holdings data are also needed, and no free daily price series can stand in for any of them.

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
      `python -m pipeline review accrual-short-arbitrage-hirshleifer-2011 --match yes` (or `--match no --note "..."`)
