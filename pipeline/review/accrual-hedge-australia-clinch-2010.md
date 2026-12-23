# Accrual Anomaly Hedge Portfolio in Australian Stocks (`accrual-hedge-australia-clinch-2010`)

- Outcome: **not_replicable** on 2026-12-23 (AI-generated, unverified)
- Paper: The accrual anomaly: Australian evidence (Greg Clinch, Damian Fuller, Brett Govendir, Peter Wells, 2010). https://doi.org/10.1111/j.1467-629x.2010.00380.x
- Found by: openalex (`doi:10.1111/j.1467-629x.2010.00380.x`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: not_replicable. The paper's hedge portfolio is sorted on reported accruals computed from financial statements (earnings minus operating cash flow), which no free daily price series can provide, even approximately.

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
      `python -m pipeline review accrual-hedge-australia-clinch-2010 --match yes` (or `--match no --note "..."`)
