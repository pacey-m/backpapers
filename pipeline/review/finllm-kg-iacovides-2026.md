# News Sentiment Long-Short with 10-K Knowledge Graph Context (`finllm-kg-iacovides-2026`)

- Outcome: **not_replicable** on 2026-12-25 (AI-generated, unverified)
- Paper: FinLLM-KG: Knowledge Graph-Enhanced LLMs for Financial Sentiment Analysis in Algorithmic Trading (Giorgos Iacovides, Oliver Hannibal, Wuyang Zhou, Danilo Mandic, 2026). https://arxiv.org/abs/2610.36083
- Found by: arxiv (`arxiv:2610.36083`); text used: arXiv HTML (https://arxiv.org/html/2610.36083), references and proofs removed (4,650 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: not_replicable. The long-short signal is a language model's sentiment score on company news, enriched with a knowledge graph built from SEC 10-K filings. No free daily price series can supply or approximate these inputs.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: 3.15, annual return: 0.4869, annual vol: None
- Where: Table 1, Top-k Triples (k=4) row: daily 35% long-short S&P 100 portfolio, news from February 2015 to June 2021, no transaction costs, zero risk-free rate. The company-profile variant has Sharpe 3.07 and the article-only baseline 2.55.

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review finllm-kg-iacovides-2026 --match yes` (or `--match no --note "..."`)
