# Advertising Activity Cross-Sectional Equity Ranking (`advertising-activity-ranking-cricchio-2026`)

- Outcome: **not_replicable** on 2026-12-16 (AI-generated, unverified)
- Paper: Advertising Activity as an Alternative Data Signal for Equity Investing (Francesco Cricchio, Matteo Campellone, 2026). https://doi.org/10.2139/ssrn.7692698
- Found by: ssrn (`doi:10.2139/ssrn.7692698`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: not_replicable. The core signal is weekly modelled digital advertising spend from a proprietary panel (Oxford Data Plan Advertiser Insights mapped to companies by Brain). No free daily price series can approximate it.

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
      `python -m pipeline review advertising-activity-ranking-cricchio-2026 --match yes` (or `--match no --note "..."`)
