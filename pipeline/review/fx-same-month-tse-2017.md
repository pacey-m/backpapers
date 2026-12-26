# Same-Calendar-Month Seasonality in Currency Futures (`fx-same-month-tse-2017`)

- Outcome: **published** on 2026-12-26 (AI-generated, unverified)
- Paper: Return seasonality in the foreign exchange market (Yiuman Tse, 2017). https://doi.org/10.1080/13504851.2017.1290766
- Found by: openalex (`doi:10.1080/13504851.2017.1290766#same-calendar-month-selection-in-currency-futures`); text used: abstract only (no open full text)
- One of several strategies in this paper: Same-calendar-month selection in currency futures: Each month-end, rank 6E=F, 6J=F, 6B=F, 6A=F, 6C=F, 6S=F and 6N=F by their average return in the coming calendar month in earlier years, then go long the top two and short the bottom two, equal-weighted and rebalanced monthly. The engine's window of about 700 sessions allows only about two prior years, far fewer than the paper is likely to have used.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The same-calendar-month ranking needs only daily prices of the seven listed currency futures. It is a cross-sectional signal, distinct from a fixed January or April calendar trade.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Build month-end closes by grouping each column by (year, month) and taking the last non-NaN value. The decision date is the last session of its month, so its own month is complete. With decision month (Y, M), the holding month is (Y, M+1), or (Y+1, 1) if M = 12. The two returns needed are for that calendar month in holding year - 1 and holding year - 2, and each also needs the preceding month-end close. Do not substitute other months if one is missing; the future is then ineligible. Do not use price levels for anything except ratios. Sort by (-score, ticker).

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review fx-same-month-tse-2017 --match yes` (or `--match no --note "..."`)
