# ETH vs BTC Rolling Hedge-Ratio Spread (`eth-btc-hedge-spread-yousaf-2020`)

- Outcome: **published** on 2026-12-23 (AI-generated, unverified)
- Paper: The COVID-19 outbreak and high frequency information transmission between major cryptocurrencies: Evidence from the VAR-DCC-GARCH approach (Imran Yousaf, Shoaib Ali, 2020). https://doi.org/10.1016/j.bir.2020.10.003
- Found by: openalex (`doi:10.1016/j.bir.2020.10.003#rolling-hedge-ratio-eth-vs-btc-spread`); text used: abstract only (no open full text)
- One of several strategies in this paper: Rolling hedge-ratio ETH vs BTC spread: Daily (UTC) rebalance: long ETH-USD and short BTC-USD with weight equal to the rolling 30-day minimum-variance hedge ratio (cov/var of daily returns, capped at 1), tilted toward the coin with the better last-7-day return. This is a market-neutral relative-value test of the paper's hedge-ratio analysis.
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The paper's hedge-ratio analysis for the Bitcoin-Ethereum pair can be turned into a daily market-neutral ETH-vs-BTC spread using free daily crypto closes. Only the abstract is available, so the implementation details are our own assumptions.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use simple daily returns. If var(BTC) is 0 or the data is insufficient, hold no position. Weights change slightly each day, so skipping tiny rebalances is optional but not required.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review eth-btc-hedge-spread-yousaf-2020 --match yes` (or `--match no --note "..."`)
