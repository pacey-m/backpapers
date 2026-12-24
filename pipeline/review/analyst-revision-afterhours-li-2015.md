# Analyst Recommendation Revisions after Corporate News (After-Hours vs Regular-Hour) (`analyst-revision-afterhours-li-2015`)

- Outcome: **not_replicable** on 2026-12-24 (AI-generated, unverified)
- Paper: Do Analyst Stock Recommendations Piggyback on Recent Corporate News? An Analysis of Regular‐Hour and After‐Hours Revisions (Edward Xuejun Li, K. Ramesh, Min Shen, Joanna S. Wu, 2015). https://doi.org/10.1111/1475-679x.12083
- Found by: openalex (`doi:10.1111/1475-679x.12083`); text used: abstract only (open-access PDF: HTTP 403 for https://onlinelibrary.wiley.com/doi/pdfdirect/10.1111/1475-679X.12083)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: not_replicable. The paper is an event study of analyst recommendation revisions and the corporate news that precedes them, with intraday price reactions to after-hours revisions. Its signal needs analyst revision timestamps and a corporate news database, which no free daily price series provides.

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
      `python -m pipeline review analyst-revision-afterhours-li-2015 --match yes` (or `--match no --note "..."`)
