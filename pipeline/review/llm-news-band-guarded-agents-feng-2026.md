# Multi-Agent LLM News Reader with Band-Guarded Weekly Long-Only Book (`llm-news-band-guarded-agents-feng-2026`)

- Outcome: **not_replicable** on 2026-12-18 (AI-generated, unverified)
- Paper: Track or Follow? A Jev-Compatible Multi-Agent Trading System When Web News Lags the Market (Yebo Feng, Guangyan Gan, Liangrui Pan, Ruichao Liang, Cong Wu, Jiahua Xu, Yang Liu, 2026). https://arxiv.org/abs/2611.10414
- Found by: arxiv (`arxiv:2611.10414`); text used: arXiv HTML (https://arxiv.org/html/2611.10414)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: not_replicable. The paper's core signal is LLM-read typed judgments of per-item Benzinga news text, which cannot be derived from daily prices. The price-only parts (technical and fundamentals agents, trusted logit) are not the paper's contribution, and the code-only twin it reports has no detectable rank information.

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
      `python -m pipeline review llm-news-band-guarded-agents-feng-2026 --match yes` (or `--match no --note "..."`)
