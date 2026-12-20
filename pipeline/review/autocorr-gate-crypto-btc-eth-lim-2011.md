# Significance-Gated Rolling Autocorrelation Rule on BTC and ETH (`autocorr-gate-crypto-btc-eth-lim-2011`)

- Outcome: **published** on 2026-12-20 (AI-generated, unverified)
- Paper: Are US stock index returns predictable? Evidence from automatic autocorrelation-based tests (Kian‐Ping Lim, Wei wei Luo, Jae Hwan Kim, 2011). https://doi.org/10.1080/00036846.2011.613782
- Found by: openalex (`doi:10.1080/00036846.2011.613782#autocorrelation-gate-on-btc`); text used: abstract only (no open full text)
- One of several strategies in this paper: Autocorrelation gate on BTC: Same significance-gated rolling lag-1 autocorrelation rule (365-day window) on BTC-USD and ETH-USD, rebalanced daily.
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract describes rolling-window autocorrelation tests; a significance-gated lag-1 autocorrelation sign rule can be built on BTC-USD and ETH-USD with daily closes. Details are assumed from the abstract only.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use log returns; the window needs 366 closes. If fewer than 366 closes exist, hold 0. Compute the autocorrelation with the sample mean subtracted: sum((r_t-m)(r_{t-1}-m))/sum((r_t-m)^2). Treat each coin independently.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review autocorr-gate-crypto-btc-eth-lim-2011 --match yes` (or `--match no --note "..."`)
