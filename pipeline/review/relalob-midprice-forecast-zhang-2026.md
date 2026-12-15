# RelaLOB Relative-State Order Book Mid-Price Forecasting (`relalob-midprice-forecast-zhang-2026`)

- Outcome: **not_replicable** on 2026-12-15 (AI-generated, unverified)
- Paper: Probabilistic mid-price forecasting with relative order book representations (Peiguang Zhang, Heping Fang, Peng Yang, 2026). https://arxiv.org/abs/2612.21695
- Found by: arxiv (`arxiv:2612.21695`); text used: arXiv HTML (https://arxiv.org/html/2612.21695), cut to the first 200,000 of 291,391 characters
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: not_replicable. The paper is a probabilistic mid-price forecasting study that needs ten-level limit order book snapshots (Shanghai Level-2 and LOBSTER NASDAQ data). Free daily closing prices cannot provide that, and the paper itself says it does not test a trading strategy or profitability.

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
      `python -m pipeline review relalob-midprice-forecast-zhang-2026 --match yes` (or `--match no --note "..."`)
