# Mutual Fund Industry Selectivity Persistence (`fund-industry-selectivity-busse-2012`)

- Outcome: **not_replicable** on 2026-12-24 (AI-generated, unverified)
- Paper: Mutual Fund Industry Selection and Persistence (Jeffrey A. Busse, Qing Tong, 2012). https://doi.org/10.1093/rapstu/ras004
- Found by: openalex (`doi:10.1093/rapstu/ras004`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: not_replicable. The paper's strategy ranks mutual funds by the past performance of their industry allocations, which needs quarterly fund holdings and a fund-level SIC industry classification. No free daily price series can supply this, even approximately.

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
      `python -m pipeline review fund-industry-selectivity-busse-2012 --match yes` (or `--match no --note "..."`)
