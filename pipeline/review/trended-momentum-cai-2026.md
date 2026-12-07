# Trended Momentum: Momentum Among Stocks with Clear Price Trends (`trended-momentum-cai-2026`)

- Outcome: **published** on 2026-12-07 (AI-generated, unverified)
- Paper: Trended Momentum (Charlie Xiaowu Cai, Lin Peng, Kevin Keasey, 2026). https://doi.org/10.1017/s0022109026103275
- Found by: openalex (`doi:10.1017/s0022109026103275`); text used: open-access PDF (https://eprints.whiterose.ac.uk/id/eprint/246924/1/26353_Trended_Momentum.pdf), read in memory
- Model: claude-opus-5-5
- Decision: replicate. The core signal uses only daily prices: the 11-month return skipping the latest month, and the R² of a regression of daily prices on time over the same window. A double sort on these two can be run on point-in-time S&P 500 members.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: 0.1268, annual vol: None
- Where: Abstract/Introduction and Table 2 Panel A: the equal-weighted WML in the highest trend-clarity quintile earns 6.34% over the six-month holding period (12.68% annualized), against 3.45% for unconditional momentum. Gross returns on CRSP 1926-2023, quintile x quintile sequential sort; no Sharpe ratio reported.

## Notes from extraction to coding
Month-end sessions: take the last available session of each calendar month in the price index. For a cohort formed at month-end m_k, P_a is the close at month-end m_k minus 12 months and P_b the close at month-end m_k minus 1 month. The regression window is the sessions after the P_a date through the P_b date (about 231 sessions); compute R² as the squared correlation between price and time index, ignoring NaNs, and require at least 200 valid prices. Eligibility also requires P_a and P_b to be non-NaN. Use pandas qcut-style quintiles on ranks (rank(method='first') then 5 equal buckets) to avoid duplicate-edge errors; with the nested sort, quintile sizes within a PRET quintile of about 100 stocks are about 20. If a cell is empty, that leg is zero for that cohort. Recompute all 6 cohorts at each month-end from the price window: 6 cohorts plus a 12-month lookback need about 18 months of history, well within 700 sessions, and early in the data fewer cohorts are available. Final weights are the sum over cohorts of cohort_weights/6, so a stock in several cohorts accumulates weight. Return 0 for every other current member.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review trended-momentum-cai-2026 --match yes` (or `--match no --note "..."`)
