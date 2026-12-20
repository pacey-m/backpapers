# Two-State Volatility Regime Timing on Major Cryptocurrencies (`regime-state-timing-crypto-bejaoui-2019`)

- Outcome: **published** on 2026-12-20 (AI-generated, unverified)
- Paper: Market dynamics, cyclical patterns and market states (Azza Béjaoui, Salim Ben Sassi, Jihed Majdoub, 2019). https://doi.org/10.1108/sef-08-2019-0302
- Found by: openalex (`doi:10.1108/sef-08-2019-0302`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. Only the abstract is available. It says two market states exist for BTC, LTC, ETH and XRP and that identifying them supports market timing. A price-only volatility-state proxy of the Markov-switching model can be traded.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use only data up to and including the decision day. Weights for a coin with fewer than 140 days of history are 0. Cash earns nothing. Crypto calendar is 7 days a week.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review regime-state-timing-crypto-bejaoui-2019 --match yes` (or `--match no --note "..."`)
