# Deep Learning Mid-Price Direction Prediction from the Limit Order Book (PVSLOB, VGLOB, SAL) (`lob-midprice-pvslob-muralidharan-2026`)

- Outcome: **not_replicable** on 2026-12-21 (AI-generated, unverified)
- Paper: Beyond DeepLOB: Novel Deep Learning Architectures for Mid-Price Prediction of Limit Order Book (Sreraman Muralidharan, 2026). https://arxiv.org/abs/2612.31148
- Found by: arxiv (`arxiv:2612.31148`); text used: arXiv HTML (https://arxiv.org/html/2612.31148)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: not_replicable. The paper compares deep-learning architectures for classifying mid-price direction from FI-2010 limit order book snapshots (event-based, 10 levels of bid/ask prices and volumes). It describes no trading rule, and the signal needs order book data that free daily closing prices cannot supply, even approximately.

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
      `python -m pipeline review lob-midprice-pvslob-muralidharan-2026 --match yes` (or `--match no --note "..."`)
