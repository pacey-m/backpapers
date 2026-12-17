# Logos-Style Forum Post Long-Short Portfolio (`logos-post-structure-ls-chen-2026`)

- Outcome: **not_replicable** on 2026-12-17 (AI-generated, unverified)
- Paper: Logos vs. pathos: Which speaks louder in financial markets? (Zhuo Chen, Yunmiao Zhang, Honghai Yu, Qichen Zhou, 2026). https://doi.org/10.1016/j.iref.2026.106026
- Found by: openalex (`doi:10.1016/j.iref.2026.106026`); text used: abstract only (open-access PDF: HTTP 403 for https://www.sciencedirect.com/science/article/pii/S1059056026011408/pdf)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: not_replicable. The core signal is the text style (punctuation and logical structure) of five million posts on Snowball, a Chinese stock forum. No free daily price series can approximate it.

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
      `python -m pipeline review logos-post-structure-ls-chen-2026 --match yes` (or `--match no --note "..."`)
