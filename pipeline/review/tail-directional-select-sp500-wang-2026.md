# Directional Tail-Based Stock Selection with Calibrated Forecast Intervals (`tail-directional-select-sp500-wang-2026`)

- Outcome: **published** on 2026-12-09 (AI-generated, unverified)
- Paper: Beyond Point Forecasts: Tail Information and Equity Portfolio Formation (Yifei Wang, 2026). https://doi.org/10.2139/ssrn.7685651
- Found by: ssrn (`doi:10.2139/ssrn.7685651`); text used: abstract only (no open full text)
- Model: claude-opus-5-5
- Decision: replicate. Only the abstract is available, and the paper's machine-learning forecasts use many firm characteristics that free data cannot supply. Its core portfolio idea can still be tested on S&P 500 members with prices only: rank a point forecast, build upper- and lower-tail measures from forecast intervals calibrated on past errors, and select longs and shorts with separate directional signals. The result is a loose, low-confidence proxy.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Month-end dates come from the price index (last session per calendar month). The decision date t is itself a month-end. The training month-ends are the 12 before t whose following month-end is at or before t, so the most recent target is the month ending at t. A stock enters a training month only if it has all features at s and a close at the next month-end. Before fitting, compute ranks and demeaning per month on the available stocks. Use numpy lstsq for the OLS. Exclude sigma <= 0 or NaN. The history is limited to about 500 sessions, so 12-1 momentum (252 sessions) plus 12 training months may not fit early on: use as many training months as the history allows (minimum 6), and return no positions (all zero) if fewer than 6 exist. Use np.quantile with linear interpolation. Leg size is floor(0.1*N), at least 1. Remove overlaps after selection; do not refill.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review tail-directional-select-sp500-wang-2026 --match yes` (or `--match no --note "..."`)
