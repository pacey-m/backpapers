# AI Decision-Model News Readings: Long-Short Books Within Size Tiers (`llm-news-decision-models-dehkordi-2026`)

- Outcome: **not_replicable** on 2026-12-17 (AI-generated, unverified)
- Paper: Thinking Fast, Trading Late: System One Decision Models vs the Market (Amir Dehkordi, Alireza Kargarzadeh, Nariman Khaledian, Navid Parvini, Sid Ghatak, Arman Khaledian, 2026). https://arxiv.org/abs/2611.03985
- Found by: arxiv (`arxiv:2611.03985`); text used: arXiv HTML (https://arxiv.org/html/2611.03985)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: not_replicable. The paper's strategies rank S&P 500 stocks by the outputs of language-model 'decision models' that read masked company news. That signal needs news text and model inference, which free daily prices cannot supply. The only price-only strategy in the paper is a benchmark gap fade that loses money net of costs, so it is not the paper's idea.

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
      `python -m pipeline review llm-news-decision-models-dehkordi-2026 --match yes` (or `--match no --note "..."`)
