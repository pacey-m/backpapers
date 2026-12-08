# Crypto Perpetual Funding-Rate Carry (`crypto-funding-carry-zamani-2026`)

- Outcome: **not_replicable** on 2026-12-08 (AI-generated, unverified)
- Paper: Crowded Carry: Crash Risk in Currency and Crypto Markets † (Reza Zamani, Paraj Goyal, 2026). https://doi.org/10.2139/ssrn.7731319
- Found by: ssrn (`doi:10.2139/ssrn.7731319#crypto-perpetual-funding-rate-carry`); text used: abstract only (no open full text)
- One of several strategies in this paper: Crypto perpetual funding-rate carry: Each period, take market-neutral positions in Binance perpetual futures across coins to collect funding payments, going against the side that pays extreme funding, hedged so there is no directional Bitcoin exposure. It needs perpetual-futures funding-rate data, which daily spot prices cannot supply.
- Model: claude-opus-5-5
- Decision: not_replicable. The strategy's signal and its return both come from perpetual-futures funding rates on Binance. Daily spot crypto prices cannot supply funding rates or funding income, even approximately, and the engine has no futures.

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
      `python -m pipeline review crypto-funding-carry-zamani-2026 --match yes` (or `--match no --note "..."`)
