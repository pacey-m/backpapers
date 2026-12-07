# Bitcoin Rate-Cumulative Valuation Bands (Price vs On-Chain Flow Base) (`rate-cumulative-btc-value-alameddin-2026`)

- Outcome: **not_replicable** on 2026-12-07 (AI-generated, unverified)
- Paper: A Rate-Cumulative Valuation Model for Bitcoin, with a Next-Cycle Forecast and an Out-of-Sample Backtest (C Alameddin, 2026). https://doi.org/10.5281/zenodo.24349247
- Found by: openalex (`doi:10.5281/zenodo.24349247`); text used: open-access PDF (https://zenodo.org/records/24358810/files/A_Rate-Cumulative_Valuation_Model_for_Bitcoin_with_a_Next-Cycle_Forecast_and_an_Out-of-Sample_Backtest.pdf), read in memory
- Model: claude-opus-5-5
- Decision: not_replicable. The paper is mainly a valuation model, but it suggests using the price-to-base ratio p/S as a trading signal. The base S comes from monthly on-chain transaction volumes in USD and BTC (Blockchain.com), which no free daily price series provides or approximates.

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
      `python -m pipeline review rate-cumulative-btc-value-alameddin-2026 --match yes` (or `--match no --note "..."`)
