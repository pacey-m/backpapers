# Accrual Characteristic vs Accrual Factor Mimicking Portfolio (`accrual-factor-mispricing-hirshleifer-2011`)

- Outcome: **not_replicable** on 2026-12-19 (AI-generated, unverified)
- Paper: The Accrual Anomaly: Risk or Mispricing? (David A. Hirshleifer, Kewei Hou, Siew Hong Teoh, 2011). https://doi.org/10.1287/mnsc.1100.1289
- Found by: openalex (`doi:10.1287/mnsc.1100.1289`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: not_replicable. The paper's core signal is the accounting accrual characteristic (earnings minus cash flow, from balance sheets and income statements), plus an accrual factor-mimicking portfolio built from it. Daily price data cannot supply this, even approximately.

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
      `python -m pipeline review accrual-factor-mispricing-hirshleifer-2011 --match yes` (or `--match no --note "..."`)
