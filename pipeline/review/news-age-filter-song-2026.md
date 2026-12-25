# Age-Filtered LLM Filing Signals for Weekly Stock Allocation (`news-age-filter-song-2026`)

- Outcome: **not_replicable** on 2026-12-25 (AI-generated, unverified)
- Paper: When News Gets Old: Portfolio Allocation with Reinforcement Learning and Large Language Models (Bolin Song, Surui Xiang, 2026). https://arxiv.org/abs/2610.30564
- Found by: arxiv (`arxiv:2610.30564`); text used: arXiv HTML (https://arxiv.org/html/2610.30564), references and proofs removed (2,303 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: not_replicable. The strategy's signal is a large language model's reading of companies' SEC periodic filings, filtered by report age, which cannot be computed or approximated from daily prices. The market-data-only variant is a trained reinforcement-learning comparison arm rather than a stated trading rule.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: 1.12, annual return: 0.1843, annual vol: None
- Where: Table II, LLM (GPT-4.1 mini) with Market Data + Filtered News, four-week news delay, after 10 bp costs, average of the annual tests for 2023-2025; Sharpe uses a zero risk-free rate.

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review news-age-filter-song-2026 --match yes` (or `--match no --note "..."`)
