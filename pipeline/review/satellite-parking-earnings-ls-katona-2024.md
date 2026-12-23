# Satellite Parking-Lot Traffic Earnings Announcement Long-Short (`satellite-parking-earnings-ls-katona-2024`)

- Outcome: **not_replicable** on 2026-12-23 (AI-generated, unverified)
- Paper: On the Capital Market Consequences of Big Data: Evidence from Outer Space (Zsolt Katona, Marcus Painter, Panos N. Patatoukas, Jean Zeng, 2024). https://doi.org/10.1017/s0022109023001448
- Found by: openalex (`doi:10.1017/s0022109023001448`); text used: open-access PDF (https://www.cambridge.org/core/services/aop-cambridge-core/content/view/2F5F99D68D1F8940F61578F198D6C005/S0022109023001448a.pdf/div-class-title-on-the-capital-market-consequences-of-big-data-evidence-from-outer-space-div.pdf), read in memory
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: not_replicable. The core signal is year-over-year growth in satellite-measured parking lot fill rates for 44 retailers (RS Metrics), proprietary data that no free daily price series can approximate. The trade is a long/short around earnings announcements, which also needs earnings dates.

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
      `python -m pipeline review satellite-parking-earnings-ls-katona-2024 --match yes` (or `--match no --note "..."`)
