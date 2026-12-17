# LLM News-Embedding Expected Return Long-Short Portfolio (`llm-news-embedding-ls-chen-2026`)

- Outcome: **not_replicable** on 2026-12-17 (AI-generated, unverified)
- Paper: Expected Returns and Large Language Models (Yifei Chen, Bryan T. Kelly, Dacheng Xiu, 2026). https://doi.org/10.2139/ssrn.4416687
- Found by: ssrn (`doi:10.2139/ssrn.4416687`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: not_replicable. The core signal is an LLM embedding of full-text financial news used to predict cross-sectional stock returns. No free daily price series can provide or approximate it. The abstract also gives no price-only rule that could be tested.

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
      `python -m pipeline review llm-news-embedding-ls-chen-2026 --match yes` (or `--match no --note "..."`)
