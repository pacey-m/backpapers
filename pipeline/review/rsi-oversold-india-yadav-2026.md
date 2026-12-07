# RSI 30/55 Oversold Reversal on Indian Equities (`rsi-oversold-india-yadav-2026`)

- Outcome: **published** on 2026-12-07 (AI-generated, unverified)
- Paper: Do Simple Trading Rules Survive Out of Sample? Evidence On Backtest Overfitting and Trading Costs from Indian Equity Indices, With Lessons for No-Code Backtesting Platforms (Ayush Yadav, Bhojraj Shewale, 2026). https://doi.org/10.64388/ire1725814
- Found by: openalex (`doi:10.64388/ire1725814#rsi-mean-reversion-on-indian-equities`); text used: open-access PDF (https://www.irejournals.com/formatedpaper/1725814.pdf), read in memory
- One of several strategies in this paper: RSI mean reversion on Indian equities: Go long the India index (proxy INDA) when the 14-day RSI falls below 30, and exit to cash when it rises above 55. Signals are checked daily at the close; the strategy is long or cash, with no shorts.
- Model: claude-opus-5-5
- Decision: replicate. The RSI(14) 30/55 mean-reversion rule needs only daily closes of an India equity index, and the US-listed India ETF INDA serves as a proxy. The signal family (oversold reversal, in the market about a fifth of the time) differs from the main entry's moving-average crossover trend rule.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: 0.16, annual return: 0.011, annual vol: 0.098
- Where: Table 2, Nifty 50, full sample Feb 2012 to Nov 2026, RSI 30/55 rule at 0.10% cost per side (price index, cash earns zero).

## Notes from extraction to coding
Do not rely only on current holdings to know the long/flat state. Rebuild the state deterministically each call: replay the entry/exit rule over the whole available price window, starting flat once the RSI is defined, and take the state at the last date. Compare it with the current position and return the target weight only when it changes; otherwise return no change. Replaying the full window keeps the state consistent at the first decision and across calls. Wilder smoothing needs a warm-up: use all available history, at least 14 changes plus about 100 more sessions before trusting the RSI. Return no change, or cash, until the RSI is defined.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review rsi-oversold-india-yadav-2026 --match yes` (or `--match no --note "..."`)
