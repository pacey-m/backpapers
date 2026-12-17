# Residual Heterogeneity Index (RHI) Long-Short in Chinese A-Shares (`residual-heterogeneity-rhi-china-mi-2026`)

- Outcome: **not_replicable** on 2026-12-17 (AI-generated, unverified)
- Paper: Beyond Policy Alignment: Residual Heterogeneity and the Cross-Section of Stock Returns in China (Xianhua Mi, Zizhuo Song, Guohao Tang, 2026). https://doi.org/10.2139/ssrn.7718638
- Found by: ssrn (`doi:10.2139/ssrn.7718638`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: not_replicable. The core signal (residual heterogeneity index) is built by an LLM scoring Chinese A-share annual-report text against policy texts. No free daily price series can approximate it, and Chinese A-share stocks are not in the engine's universe.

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
      `python -m pipeline review residual-heterogeneity-rhi-china-mi-2026 --match yes` (or `--match no --note "..."`)
