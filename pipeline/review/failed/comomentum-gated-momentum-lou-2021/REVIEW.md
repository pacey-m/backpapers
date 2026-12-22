# Comomentum-Gated Long-Short Momentum (`comomentum-gated-momentum-lou-2021`)

- Outcome: **failed** on 2026-12-22 (AI-generated, unverified)
- Paper: Comomentum: Inferring Arbitrage Activity from Return Correlations (Dong Lou, Christopher Polk, 2021). https://doi.org/10.1093/rfs/hhab117
- Found by: openalex (`doi:10.1093/rfs/hhab117`); text used: open-access PDF (https://researchonline.lse.ac.uk/id/eprint/109318/1/Comomentum.pdf), read in memory
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. Comomentum can be computed from S&P 500 members' daily prices (average abnormal correlation within the momentum winner and loser deciles), and the paper's result is that it predicts weaker momentum returns, which gives a long-short momentum strategy gated by crowding.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Need a window of 252 sessions for ranking plus the history for earlier month-ends; for past month-end k (k*21 sessions back) use only data up to that date, using whichever stocks have full data in that window (members on the current date with full history are fine). Drop stocks with NaNs in the window. If fewer than 12 past COM values exist, hold nothing. Decile size = n/10, at least 5 stocks. Correlation of stock i with the mean of the others in its decile: (sum - x_i)/(n-1). Skip stocks with zero variance.

## Validation
- Code attempts: 2 (passed on the first try: no)
- Attempt 1 failed: data_coverage: SP500 prices start 2016-01-04 (Alpaca's free history); lookback 700 reaches back further, so use a lookback of at most 502

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review comomentum-gated-momentum-lou-2021 --match yes` (or `--match no --note "..."`)
