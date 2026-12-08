# Calendar-Month Seasonality Stock Ranker (S&P 500) (`calendar-month-seasonal-ranker-mohan-2026`)

- Outcome: **published** on 2026-12-08 (AI-generated, unverified)
- Paper: Do Machine Learning Rankers Rescue Calendar-Month Seasonality? A Point-in-Time Walk-Forward Evaluation of Seasonal Stock Selection (Vijayakumar Sitha Mohan, 2026). https://doi.org/10.2139/ssrn.7685359
- Found by: ssrn (`doi:10.2139/ssrn.7685359`); text used: abstract only (no open full text)
- Model: claude-opus-5-5
- Decision: replicate. The core signal, a stock's past return in the same calendar month, can be computed from daily closes of point-in-time S&P 500 members. The paper's machine-learning rankers and long seasonal histories cannot be reproduced, so we test a rule-based seasonal ranker as a loose, low-confidence proxy.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Derive month-end dates from the price index: take the last session of each calendar month. The current decision date is itself a month-end. The return for calendar month m one year ago runs from month-end index -12 to -11 relative to the current month-end (index 0). Two years ago it runs from -24 to -23. Count positions within the list of month-ends that are available in the window. If the window has fewer than 13 month-ends, return no weights (stay in cash) until enough history exists. Treat NaN prices as unavailable. Use nanmean over the two lag returns. Break ties by ticker order so results are deterministic. The number selected is floor(0.1 * number scored), with a minimum of 1.

## Validation
- Code attempts: 2 (passed on the first try: no)
- Attempt 1 failed: data_coverage: SP500 prices start 2016-01-04 (Alpaca's free history); lookback 520 reaches back further, so use a lookback of at most 502

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review calendar-month-seasonal-ranker-mohan-2026 --match yes` (or `--match no --note "..."`)
