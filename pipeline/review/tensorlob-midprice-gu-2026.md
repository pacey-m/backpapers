# TensorLOB Mid-Price Movement Forecasting (`tensorlob-midprice-gu-2026`)

- Outcome: **not_replicable** on 2026-12-17 (AI-generated, unverified)
- Paper: TensorLOB: Structure-Preserving Tensor Learning for Limit Order Book Forecasting (Yuxuan Gu, Danilo Mandic, 2026). https://arxiv.org/abs/2611.02866
- Found by: arxiv (`arxiv:2611.02866`); text used: arXiv HTML (https://arxiv.org/html/2611.02866)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: not_replicable. The paper is a deep-learning classifier for mid-price movement on the FI-2010 limit order book benchmark. Its core signal needs tick-level, multi-level order book data (prices and volumes at 10 levels on each side) and a trained neural network. No free daily price series can supply this, and the paper describes no trading rule or backtest.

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
      `python -m pipeline review tensorlob-midprice-gu-2026 --match yes` (or `--match no --note "..."`)
