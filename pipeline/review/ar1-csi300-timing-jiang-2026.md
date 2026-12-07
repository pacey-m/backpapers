# Rolling AR(1) Long-or-Cash Timing on the CSI 300 (`ar1-csi300-timing-jiang-2026`)

- Outcome: **published** on 2026-12-07 (AI-generated, unverified)
- Paper: A Backtesting Experiment of the Workingness of an AR (1) Trading Strategy on the CSI 300 (Xuanlin Jiang, 2026). https://doi.org/10.54254/2754-1169/2026.ab39232
- Found by: openalex (`doi:10.54254/2754-1169/2026.ab39232`); text used: open-access PDF (https://aemps.ewapub.com/article/view/39232.pdf), read in memory
- Model: claude-opus-5-5
- Decision: replicate. The strategy is a rolling AR(1) forecast of next-day index returns that holds the index when the forecast is positive and cash otherwise. It needs only daily closes, and the US-listed CSI 300 ETF ASHR (trading since late 2013) can be used as a proxy for the CSI 300 index.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: 0.01, annual return: 0.014, annual vol: 0.1572
- Where: Section 4.3 and the abstract: AR(1) long-or-cash strategy on the CSI 300 price index, 17 Jan 2011 to 31 Dec 2025, no transaction costs. The return is the annualized geometric return. The Sharpe ratio uses a 2.5% risk-free rate. Annualized volatility is reported in the text as 15.72.

## Notes from extraction to coding
Require at least 252 closing prices before the first signal; until then, return weight 0. Use numpy OLS with x = r[:-1] and y = r[1:] over the last 251 log returns. If x has zero variance, set b = 0 and a = mean(y). Drop NaNs before fitting. Return the same target every day; the engine handles the case where nothing changes.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review ar1-csi300-timing-jiang-2026 --match yes` (or `--match no --note "..."`)
