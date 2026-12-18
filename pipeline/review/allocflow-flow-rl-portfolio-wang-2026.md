# AllocFlow: Flow-Matching Portfolio Policy with Imitation and Group-Relative RL (`allocflow-flow-rl-portfolio-wang-2026`)

- Outcome: **not_replicable** on 2026-12-18 (AI-generated, unverified)
- Paper: AllocFlow: End-to-End Portfolio Trading Action Generation from Raw Market Data (Annan Wang, Yuchen Xie, Yu Cen, Leon Liangyu Chen, Qianyu Julie Zhu, Xin Li, Tianyi Wei, Weisi Lin, 2026). https://arxiv.org/abs/2611.19937
- Found by: arxiv (`arxiv:2611.19937`); text used: arXiv HTML (https://arxiv.org/html/2611.19937)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: not_replicable. The core strategy is a 1-billion-parameter flow Transformer on a frozen Kronos encoder, trained by imitation and then reinforcement learning on hourly OHLCV and volume of the top-20 Binance perpetuals. The engine cannot supply that model, its training, or those data. The teacher alpha formulas also depend on volume and VWAP.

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
      `python -m pipeline review allocflow-flow-rl-portfolio-wang-2026 --match yes` (or `--match no --note "..."`)
