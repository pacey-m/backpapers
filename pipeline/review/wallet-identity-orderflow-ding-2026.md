# Wallet-Identity Order Flow Features for Short-Horizon Return Prediction (`wallet-identity-orderflow-ding-2026`)

- Outcome: **not_replicable** on 2026-12-16 (AI-generated, unverified)
- Paper: Beyond Anonymous Order Flow: Wallet Identity as a Feature for Short-Horizon Return Prediction (Jingqiu Ding, Daojing Zhai, 2026). https://arxiv.org/abs/2611.05218
- Found by: arxiv (`arxiv:2611.05218`); text used: arXiv HTML (https://arxiv.org/html/2611.05218)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: not_replicable. The paper is a high-frequency return-prediction study using wallet-attributed Level-4 order book data from Hyperliquid at 100 ms resolution; the signal needs wallet identities and full order-book messages, which no free daily price series can provide. It also reports no trading strategy or profit, only R-squared gains.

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
      `python -m pipeline review wallet-identity-orderflow-ding-2026 --match yes` (or `--match no --note "..."`)
