# 10/75-Day Moving Average Crossover on Indian Equities (`sma-crossover-nifty-yadav-2026`)

- Outcome: **published** on 2026-12-07 (AI-generated, unverified)
- Paper: Do Simple Trading Rules Survive Out of Sample? Evidence On Backtest Overfitting and Trading Costs from Indian Equity Indices, With Lessons for No-Code Backtesting Platforms (Ayush Yadav, Bhojraj Shewale, 2026). https://doi.org/10.64388/ire1725814
- Found by: openalex (`doi:10.64388/ire1725814`); text used: open-access PDF (https://www.irejournals.com/formatedpaper/1725814.pdf), read in memory
- Model: claude-opus-5-5
- Decision: replicate. The paper's best-documented rule, a long-or-cash 10/75-day moving-average crossover on the Nifty 50, needs only daily closes and can be tested on the US-listed India ETF INDA.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: 0.89, annual return: 0.094, annual vol: 0.107
- Where: Table 2, Nifty 50, full sample Feb 2012 to Nov 2026, SMA 10/75 rule at a cost of 0.10% per side (in-sample Sharpe 0.87 and out-of-sample Sharpe 0.91 in Table 4).

## Notes from extraction to coding
Use a strict inequality (fast > slow) for the long condition. If fewer than 75 closes are available, return a 0 weight. Daily rebalance: returning the same target every day is fine because the engine only trades the difference.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review sma-crossover-nifty-yadav-2026 --match yes` (or `--match no --note "..."`)
