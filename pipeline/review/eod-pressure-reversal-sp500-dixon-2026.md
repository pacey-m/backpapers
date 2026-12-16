# Liquidity-Provision Reversal on S&P 500 Stocks (daily-close proxy) (`eod-pressure-reversal-sp500-dixon-2026`)

- Outcome: **published** on 2026-12-16 (AI-generated, unverified)
- Paper: Image-Based Return Predictability and Liquidity Provision (Stephen Dixon, Qi Zeng, 2026). https://doi.org/10.2139/ssrn.7790918
- Found by: ssrn (`doi:10.2139/ssrn.7790918`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract describes a liquidity-provision reversal (buy stocks that fell into the close, sell those that rose). A daily-close proxy of that reversal can be tested on point-in-time S&P 500 stocks, but the intraday and overnight details cannot be reproduced.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Signal = r_t + 0.5 * (P_{t-1}/P_{t-5} - 1), where r_t is the decision-day return and P_{t-1}/P_{t-5} is the return over the four sessions ending the day before. Use a rank on the stocks with complete data. Weights: +0.5/N_long on the lowest decile and -0.5/N_short on the highest decile. Return all zeros if fewer than 50 valid stocks.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review eod-pressure-reversal-sp500-dixon-2026 --match yes` (or `--match no --note "..."`)
