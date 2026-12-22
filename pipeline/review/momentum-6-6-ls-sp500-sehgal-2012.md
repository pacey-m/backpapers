# 6/6 Price Momentum Long-Short on S&P 500 Stocks (Indian-market anomaly study) (`momentum-6-6-ls-sp500-sehgal-2012`)

- Outcome: **published** on 2026-12-22 (AI-generated, unverified)
- Paper: A Search for Rational Sources of Stock Return Anomalies: Evidence from India (Sanjay Sehgal, Srividya Subramaniam, Laurence Porteu de la Morandière, 2012). https://doi.org/10.5539/ijef.v4n4p121
- Found by: openalex (`doi:10.5539/ijef.v4n4p121`); text used: open-access PDF (https://ccsenet.org/journal/index.php/ijef/article/download/15919/10681), read in memory
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The short-term price momentum anomaly (6/6 winners minus losers) can be computed from daily prices of S&P 500 members. The other anomalies (accruals, profitability, issuance, liquidity by turnover) need fundamentals or volume, and the size and value spreads are already in the library.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Quintile size = floor(n/5) of valid stocks. Only trade on Jun/Dec month-end dates; on other month-ends return no change (keep existing weights). On the first Jun/Dec date, enter the positions. Weights are not rebalanced for drift between decision dates.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review momentum-6-6-ls-sp500-sehgal-2012 --match yes` (or `--match no --note "..."`)
