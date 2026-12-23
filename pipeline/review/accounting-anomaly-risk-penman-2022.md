# Accounting Anomalies as Rational Expected Returns (`accounting-anomaly-risk-penman-2022`)

- Outcome: **not_replicable** on 2026-12-23 (AI-generated, unverified)
- Paper: Accounting Anomalies, Risk and Return (Stephen H. Penman, Julie Zhu, 2022). https://doi.org/10.2308/accr-50799
- Found by: openalex (`doi:10.2308/accr-50799`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: not_replicable. The paper's anomaly signals (accruals, asset growth, investment) are built from accounting statements, and no free daily price series can approximate them. The paper is also mainly about whether the anomaly returns reflect risk, not a new trading rule.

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
      `python -m pipeline review accounting-anomaly-risk-penman-2022 --match yes` (or `--match no --note "..."`)
