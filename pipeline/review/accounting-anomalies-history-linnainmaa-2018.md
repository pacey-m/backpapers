# Accounting-Based Anomaly Long-Short Portfolios Over the Twentieth Century (`accounting-anomalies-history-linnainmaa-2018`)

- Outcome: **not_replicable** on 2026-12-22 (AI-generated, unverified)
- Paper: The History of the Cross-Section of Stock Returns (Juhani T. Linnainmaa, Michael R. Roberts, 2018). https://doi.org/10.1093/rfs/hhy030
- Found by: openalex (`doi:10.1093/rfs/hhy030`); text used: abstract only (open-access PDF: HTTP 403 for https://www.nber.org/papers/w22894.pdf)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: not_replicable. The paper studies accounting-based anomaly portfolios (investment, profitability, accruals and similar) over a century of data. Their sorting signals need firm fundamentals, which no free daily price series can supply.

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
      `python -m pipeline review accounting-anomalies-history-linnainmaa-2018 --match yes` (or `--match no --note "..."`)
