# Carbon Risk Premium Long-Short with Political Connections (China A-shares) (`political-shield-carbon-premium-si-2026`)

- Outcome: **not_replicable** on 2026-12-17 (AI-generated, unverified)
- Paper: Political shield against carbon risk: Evidence from Chinese stock markets (Chengyu Si, Yanfei Sun, Yinan Ni, Jiachen Liu, 2026). https://doi.org/10.1016/j.iref.2026.106061
- Found by: openalex (`doi:10.1016/j.iref.2026.106061`); text used: abstract only (open-access PDF: HTTP 403 for https://www.sciencedirect.com/science/article/pii/S1059056026011755/pdf)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: not_replicable. The core signal is firm-level carbon emission performance combined with state-ownership and executive political-background classification. None of this can be derived from free daily prices, and the Chinese A-share stock universe is not available in the engine.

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
      `python -m pipeline review political-shield-carbon-premium-si-2026 --match yes` (or `--match no --note "..."`)
