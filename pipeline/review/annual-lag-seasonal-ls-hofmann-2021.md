# Annual-Lag Seasonality Long-Short in S&P 500 Stocks (`annual-lag-seasonal-ls-hofmann-2021`)

- Outcome: **published** on 2026-12-22 (AI-generated, unverified)
- Paper: Seasonalities in the German stock market (Daniel Hofmann, Karl Ludwig Keiber, 2021). https://doi.org/10.1007/s11408-020-00373-1
- Found by: openalex (`doi:10.1007/s11408-020-00373-1`); text used: open-access PDF (https://link.springer.com/content/pdf/10.1007/s11408-020-00373-1.pdf), read in memory
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The core idea is a cross-sectional long-short sort of stocks on past returns at annually lagged months, which can be computed from daily S&P 500 member prices. The paper's full lag-count machinery needs a 10-20 year history the engine cannot supply, so the test is cut down to the annual-lag (Heston-Sadka-type) core, which the paper reports as its baseline.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Month-end closes: group the daily closes by calendar month and take the last session of each month. At the decision date T (a month-end), signal = close at the month-end 11 months back divided by close at the month-end 12 months back, minus 1. Requires about 13 month-ends (~270 sessions) of history. Use the decile size = floor(n/10), at least 5 stocks per leg. Return an empty or zero-weight book when fewer than 50 valid names.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review annual-lag-seasonal-ls-hofmann-2021 --match yes` (or `--match no --note "..."`)
