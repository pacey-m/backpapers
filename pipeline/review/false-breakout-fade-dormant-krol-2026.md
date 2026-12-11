# Fading Failed 20-Day Breakouts of Dormant Extremes (SPY, GLD, USO) (`false-breakout-fade-dormant-krol-2026`)

- Outcome: **published** on 2026-12-11 (AI-generated, unverified)
- Paper: Steretic Logic as a Risk Filter for Trend-Following Trading Systems: Gains over Classical Rules and Limits of the Theory (Oleksandr Krol, 2026). https://doi.org/10.5281/zenodo.24969583
- Found by: openalex (`doi:10.5281/zenodo.24969583#false-breakout-fading-with-a-dormant-level-filter`); text used: open-access PDF (https://zenodo.org/records/24969584/files/sl_markets.pdf), read in memory
- One of several strategies in this paper: False-breakout fading with a dormant-level filter: When a new 20-day high closes back below the prior high (or the reverse for lows), go short (or long), but only if the broken extreme is at least 10 days old. The stop sits beyond the extreme, with a 2R target, decided daily on SPY, GLD and USO. This is a reversal signal; it lost money in the paper even with the filter.
- Model: claude-opus-5-5
- Decision: replicate. The false-breakout fade with a dormant-level filter needs only daily prices of liquid instruments, and SPY, GLD and USO are close proxies for the paper's S&P 500, gold and WTI series. It is a short-horizon reversal rule on equity and commodity ETFs, so it is clearly distinct from the main entry (a crypto/multi-asset dormant-breakout trend portfolio).

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: -0.3, annual return: -0.009, annual vol: None
- Where: Table 3, row 'FC, + dormant level (SL)', 2000-2017 period: five instruments (BTC, ETH, gold, S&P 500, WTI), daily bars, after costs, 1% risk per trade; -0.15R per trade, CAGR -0.9%, max drawdown 23.6%, Sharpe -0.30. The same row for 2018-2026 shows -0.20R per trade, CAGR -2.8%, max drawdown 25.0%, Sharpe -0.63.

## Notes from extraction to coding
Window indexing: the reference window for a signal on day t is closes[t-21 : t-1] (20 values, ending at t-2), and the breakout day is t-1. For the age test, find the position of the max (min) within that window; if the extreme value occurs more than once, use the most recent occurrence. Require age = (t-1) - index_of_extreme >= 10. Store S and the target per open position, for example by recomputing them from the entry date. The entry fills at the next close, so measure stop and target against the signal-day close as stated, and use subsequent closes for the exit checks. The holding count starts at the entry date. If an exit and a new signal occur on the same day for the same ETF, exit only and allow new signals from the next session. Warm-up needs at least 22 sessions.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review false-breakout-fade-dormant-krol-2026 --match yes` (or `--match no --note "..."`)
