# Bitcoin Hourly Lead-Lag into Ethereum and Litecoin (`btc-hourly-leadlag-eth-ltc-yousaf-2020`)

- Outcome: **published** on 2026-12-23 (AI-generated, unverified)
- Paper: The COVID-19 outbreak and high frequency information transmission between major cryptocurrencies: Evidence from the VAR-DCC-GARCH approach (Imran Yousaf, Shoaib Ali, 2020). https://doi.org/10.1016/j.bir.2020.10.003
- Found by: openalex (`doi:10.1016/j.bir.2020.10.003`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract reports return and volatility spillovers from Bitcoin to Ethereum and Litecoin on intraday data. That supports a testable hourly lead-lag rule on Coinbase 1-minute crypto bars. The paper's own exercise is a VAR-DCC-GARCH hedging analysis, so this is a loose proxy and confidence is low.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use 60-minute bars. The signal is the BTC close-to-close return over the last hour only. If BTC return is exactly zero or data are missing, keep the previous weights. Weights are ETH and LTC at +/-0.5 each, BTC 0.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review btc-hourly-leadlag-eth-ltc-yousaf-2020 --match yes` (or `--match no --note "..."`)
