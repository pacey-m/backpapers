# LLM News-Embedding Expected Return Long-Short Portfolio (`llm-news-embedding-ls-chen-2026`)

- Outcome: **not_replicable** on 2026-12-29 (AI-generated, unverified)
- Paper: Expected Returns and Large Language Models (Yifei Chen, Bryan T. Kelly, Dacheng Xiu, 2026). https://doi.org/10.2139/ssrn.4416687
- Found by: ssrn (`doi:10.2139/ssrn.4416687`); text used: full text (https://arxiv.org/html/2612.17923), read in memory, references and proofs removed (19,139 characters), cut to the first 200,000 of 404,984 characters
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: not_replicable. The main strategy ranks stocks each day on return forecasts built from language-model readings of firm-specific news articles. Our data has only prices and no news text, and no price-based signal can stand in for it.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: 5.98, annual return: 0.78, annual vol: 0.13
- Where: Table 8 (also Table 4, baseline), RIE, equal-weighted long-short quintile portfolio, out of sample 2004 to March 2026, gross of transaction costs. The value-weighted Sharpe ratio is 1.72, and the best net equal-weighted Sharpe ratio is 1.66 (Table 19, rebalancing fraction 0.5).

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review llm-news-embedding-ls-chen-2026 --match yes` (or `--match no --note "..."`)
