# 10-Month SMA Timing on Global Equity Index ETFs (`sma10-global-index-timing-afzal-2020`)

- Outcome: **published** on 2026-12-19 (AI-generated, unverified)
- Paper: Predicting Time-Lag Stock Return Using Tactical Asset Allocation Trading Strategies Across Global Stock Indices (Fahim Afzal, Pan Haiying, Farman Afzal, Faisal Ghafoor Bhatti, 2020). https://doi.org/10.5430/ijfr.v11n1p115
- Found by: openalex (`doi:10.5430/ijfr.v11n1p115`); text used: open-access PDF (http://www.sciedupress.com/journal/index.php/ijfr/article/download/16219/10253), read in memory
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The paper tests a 4-12 month simple-moving-average timing rule on global equity indices (10M is the headline). This can be run on liquid index and country ETFs with month-end closes.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use the last session close of each calendar month, built from daily data. Include the current decision-date close as the latest 'month-end' point; at a month-end rebalance this is the month-end close. Require 10 month-end observations before signalling; otherwise hold 0 for that ETF.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review sma10-global-index-timing-afzal-2020 --match yes` (or `--match no --note "..."`)
