# Resilience Beta Premium in Chinese Stocks (`resilience-beta-china-chen-2026`)

- Outcome: **not_replicable** on 2026-12-13 (AI-generated, unverified)
- Paper: Resilience Anomaly and Asset Pricing in the Chinese Stock Market (Yuzhi Chen, Jun Hu, Xinyue Li, Tao Wang, 2026). https://doi.org/10.1016/j.iref.2026.106215
- Found by: openalex (`doi:10.1016/j.iref.2026.106215`); text used: abstract only (open-access PDF: HTTP 403 for https://www.sciencedirect.com/science/article/pii/S1059056026013304/pdf)
- Model: claude-opus-5-5
- Decision: not_replicable. The core signal is each stock's beta to a resilience index built from 32 macro and firm-level indicators (accounting, liquidity, macroeconomic series) for Chinese A-shares. Neither that index nor anything close to it can be built from free daily prices.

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
      `python -m pipeline review resilience-beta-china-chen-2026 --match yes` (or `--match no --note "..."`)
