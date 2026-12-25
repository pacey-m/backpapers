# 52-Week High Momentum (`52-week-high-george-2004`)

- Outcome: **published** on 2026-12-25 (AI-generated, unverified)
- Paper: The 52‐Week High and Momentum Investing (THOMAS J. GEORGE, Chuan-Yang Hwang, 2004). https://doi.org/10.1111/j.1540-6261.2004.00695.x
- Found by: openalex (`doi:10.1111/j.1540-6261.2004.00695.x`); text used: abstract only (no open full text)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The signal is the current price divided by its 52-week high, which needs only daily prices and can be tested as a long-short cross-sectional strategy on point-in-time S&P 500 members.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Month-end dates are the last session of each calendar month in the price window; the current decision date is the latest one. About 357 sessions of history are needed for all six cohorts. Compute each cohort's ratio from the same current-member price frame, ignoring missing values when taking the maximum (at most 5 missing in the 252-row window). Do not forward-fill a missing close on f or on the decision date. Skip a cohort if K < 1. Guard against floating-point gross exposure above 2 (for example, scale by 0.999999 if needed).

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review 52-week-high-george-2004 --match yes` (or `--match no --note "..."`)
