# Bitcoin Prior-Day Return Sign Rule (`btc-24h-momentum-sign-suwanphibun-2026`)

- Outcome: **published** on 2026-12-14 (AI-generated, unverified)
- Paper: What Can Machine Learning Learn About Bitcoin's Next-Day Direction? (Wirachapong Suwanphibun, Shivesh Prakash, Xin Yang Soo, 2026). https://arxiv.org/abs/2612.18797
- Found by: arxiv (`arxiv:2612.18797`); text used: arXiv HTML (https://arxiv.org/html/2612.18797)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The paper is mostly a negative result from ML forecasters, but its one-variable momentum baseline (sign of the prior 24h return predicts the next 24h direction, AUC about 0.51) can be traded on daily BTC-USD closes. The ML models use hourly Binance order-flow features and are not reproducible.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use the daily close of the BTC-USD UTC calendar. The decision on day t uses close_t and close_{t-1}. If there is no prior close, hold cash. No other state is needed.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review btc-24h-momentum-sign-suwanphibun-2026 --match yes` (or `--match no --note "..."`)
