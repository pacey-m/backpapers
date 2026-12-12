# Distributional and Volatility Alarm Equity Exposure Overlay (Four Markets) (`drp-rv22-alarm-overlay-yang-2026`)

- Outcome: **published** on 2026-12-12 (AI-generated, unverified)
- Paper: When Do Distributional Alarms Improve Downside Risk Control? Evidence from Four Equity Markets (Fuli Yang, Tingting Qiu, 2026). https://doi.org/10.21203/rs.3.rs-11661086/v1
- Found by: openalex (`doi:10.21203/rs.3.rs-11661086/v1`); text used: open-access PDF (https://www.researchsquare.com/article/rs-11661086/latest.pdf), read in memory
- Model: claude-opus-5-5
- Decision: replicate. The paper's exposure rule cuts equity on a realized-volatility alarm and on a distributional alarm. Both alarms are built from the last 22 daily returns of each equity index, so they can be computed from daily prices. Country ETFs stand in for the four indices, and the thresholds are calibrated on the available price history.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: 0.07572, annual vol: 0.1734
- Where: Table 4, row 'RV22 + DRP'. Exchange-calendar next-session replay at 10 bp one-way cost, 2013 to June 2026, equal-market average across the four indices. Sharpe is not reported.

## Notes from extraction to coding
Compute everything per ETF from its own price column. Do not forward-fill prices across a gap when building returns: a window needs 22 consecutive valid returns. For the 5-consecutive-exceedance check on historical windows, only count consecutive windows (sessions in order); a break in valid windows resets the streak. The k-medians step is vectorisable: windows form an (n, 22) array, and distances are the mean of absolute differences to each prototype. Use numpy quantile with the default linear interpolation. The whole calibration is recomputed at every daily call, which costs O(n*22*20) per asset and is cheap. Return weights only for the four ETFs; the rest of NAV is cash.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review drp-rv22-alarm-overlay-yang-2026 --match yes` (or `--match no --note "..."`)
