# Funding-Rate Sorted Crypto Perpetual Portfolios (`crypto-funding-sort-perp-liu-2026`)

- Outcome: **not_replicable** on 2026-12-12 (AI-generated, unverified)
- Paper: What Funding Does to Crypto Factor Returns: Evidence from Perpetual Futures (CHAKSAN LIU, 2026). https://doi.org/10.2139/ssrn.7736138
- Found by: ssrn (`doi:10.2139/ssrn.7736138#funding-rate-sorted-crypto-portfolios`); text used: abstract only (no open full text)
- One of several strategies in this paper: Funding-rate sorted crypto portfolios: Each week, sort perpetual futures contracts by their recent funding rate and go long or short the extremes (for example, short the most negatively funded). This needs Binance perpetual funding-rate data, so it is not replicable with free daily prices.
- Model: claude-opus-5-5
- Decision: not_replicable. The signal is the perpetual-futures funding rate of each Binance contract, which no free daily price series provides. The strategy also earns or pays funding, so it cannot be approximated with spot prices; it is still a distinct idea from the low-volatility and momentum entries, so it is listed for reference.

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
      `python -m pipeline review crypto-funding-sort-perp-liu-2026 --match yes` (or `--match no --note "..."`)
