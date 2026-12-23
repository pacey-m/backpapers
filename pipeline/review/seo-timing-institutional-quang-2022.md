# Institutional Trading Around CEO Market Timing of Equity Offerings (`seo-timing-institutional-quang-2022`)

- Outcome: **not_replicable** on 2026-12-23 (AI-generated, unverified)
- Paper: Trading behavior of institutional investors and CEO's market timing (Luu Thu Quang, Khoa Dang Duong, 2022). https://doi.org/10.1016/j.apmrv.2022.03.002
- Found by: openalex (`doi:10.1016/j.apmrv.2022.03.002`); text used: abstract only (open-access PDF: HTTP 403 for https://www.sciencedirect.com/science/article/pii/S1029313222000100/pdf)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: not_replicable. The paper's signals are seasoned equity offering events and institutional investors' long/short trading flows, and neither can be derived from free daily adjusted closes. Only the abstract was available, and it gives no price-only rule.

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
      `python -m pipeline review seo-timing-institutional-quang-2022 --match yes` (or `--match no --note "..."`)
