# AI-Crowding Risk-Off Market Making in Crypto (`crowding-riskoff-mm-yang-2026`)

- Outcome: **not_replicable** on 2026-12-06 (AI-generated, unverified)
- Paper: The Consensus Trap: LLM-Driven Algorithmic Trading, Crowding, and Fragility in Digital Asset Markets (Yiyao Yang, 2026). https://arxiv.org/abs/2612.05866
- Found by: arxiv (`arxiv:2612.05866`); text used: arXiv PDF (https://arxiv.org/pdf/2612.05866), read in memory
- Model: claude-opus-5-5
- Decision: not_replicable. The only trading rule is a simulated crypto market-making book whose exposure is cut when an XGBoost model predicts a flash crash. Both the signal and the P&L need minute-level taker-buy order flow across 20 Binance pairs plus captured bid-ask spread, which free daily or intraday price bars cannot supply.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: 13.4137, annual return: None, annual vol: None
- Where: Table 14, AI-Crowding Risk-Off Strategy column (alert threshold 0.80, risk-off weight 0.15), equal-weighted across 10 news-intensive pairs, post-GPT-4 window 14-29 March 2023, hourly returns annualized with 8,760. Unhedged market making: -8.8761.

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review crowding-riskoff-mm-yang-2026 --match yes` (or `--match no --note "..."`)
