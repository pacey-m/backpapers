# Accrual Contribution Anomaly Portfolios (`accrual-contribution-ls-nam-2012`)

- Outcome: **not_replicable** on 2026-12-23 (AI-generated, unverified)
- Paper: The Predictive Value of Accruals and Consequences for Market Anomalies (Seunghan Nam, François Brochet, Joshua Ronen, 2012). https://doi.org/10.1177/0148558x11409149
- Found by: openalex (`doi:10.1177/0148558x11409149`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: not_replicable. The strategy sorts stocks on return predictions built from cash flow from operations and accruals, which come from financial statements. Free daily prices cannot supply them, even approximately.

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
      `python -m pipeline review accrual-contribution-ls-nam-2012 --match yes` (or `--match no --note "..."`)
