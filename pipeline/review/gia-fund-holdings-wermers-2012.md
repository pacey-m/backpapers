# Generalized Inverse Alpha from Mutual Fund Holdings (`gia-fund-holdings-wermers-2012`)

- Outcome: **not_replicable** on 2026-12-23 (AI-generated, unverified)
- Paper: Forecasting Stock Returns Through an Efficient Aggregation of Mutual Fund Holdings (Russ R. Wermers, Tong Yao, Jane Zhao, 2012). https://doi.org/10.1093/rfs/hhs111
- Found by: openalex (`doi:10.1093/rfs/hhs111`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: not_replicable. The core signal (generalized inverse alpha) aggregates the portfolio holdings of all active US equity mutual funds, weighted by fund-level estimates. This needs quarterly fund holdings data that no free daily price series can supply, even approximately.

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
      `python -m pipeline review gia-fund-holdings-wermers-2012 --match yes` (or `--match no --note "..."`)
