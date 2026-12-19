# 50-Day Moving Average Rule on Bitcoin and Ether (`ma50-crypto-btc-eth-marshall-2016`)

- Outcome: **published** on 2026-12-19 (AI-generated, unverified)
- Paper: Time series momentum and moving average trading rules (Ben R. Marshall, Nhut H. Nguyen, Nuttawat Visaltanachoti, 2016). https://doi.org/10.1080/14697688.2016.1205209
- Found by: openalex (`doi:10.1080/14697688.2016.1205209#ma-rule-on-btc-and-eth`); text used: abstract only (no open full text)
- One of several strategies in this paper: MA rule on BTC and ETH: Hold BTC-USD and ETH-USD long when the price is above its 50-day MA and stay in cash otherwise, equal weights, rebalanced daily.
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The 50-day moving-average rule from the paper can be applied directly to BTC-USD and ETH-USD daily closes. It is a distinct crypto-only variant, so it is not a near-copy of the main futures entry.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use the strict condition close > SMA50. Weights are 0.5 per coin when the signal is on and 0 otherwise. If only one coin has enough history, it still gets 0.5 or 0. Do not rescale.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review ma50-crypto-btc-eth-marshall-2016 --match yes` (or `--match no --note "..."`)
