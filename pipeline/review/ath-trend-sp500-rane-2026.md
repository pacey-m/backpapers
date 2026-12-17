# All-Time-High Trend on S&P 500 Stocks with ATR Trailing Stop (`ath-trend-sp500-rane-2026`)

- Outcome: **published** on 2026-12-17 (AI-generated, unverified)
- Paper: Legends Versus the Index: A Preregistered Backtest of Famous Traders' Published Rules (Sharven Rane, 2026). https://doi.org/10.5281/zenodo.24966072
- Found by: openalex (`doi:10.5281/zenodo.24966072#all-time-high-trend-on-s-p-500-stocks`); text used: open-access PDF (https://zenodo.org/records/24966073/files/legends-vs-index.pdf), read in memory
- One of several strategies in this paper: All-time-high trend on S&P 500 stocks: On individual S&P 500 members, buy stocks whose close is at a 252-day high, hold up to 40 equal slots, and exit on a trailing stop of 12 ATR (approximated by closes) from the highest close. Rebalanced daily with entry and exit state.
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The all-time-high trend rule uses only daily closes and can be run on point-in-time S&P 500 members with a daily entry/exit state and a trailing stop. It is long-only but spends time in cash, and it is a stock-level breakout rule, distinct from the main %R entry.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: Paper reports the ATH trend config (12 ATR(20), 40 slots) at +225% discovery (2000-2016) and +145% validation (2017-2024H1) against SPY +109% / +176%; Sharpe 0.54 discovery, 0.78 validation (Tables 2-3). No annualised return or volatility given.

## Notes from extraction to coding
Keep position state (entry date, highest close since entry) between calls. Fewer than 253 sessions of history for a stock means no signal. On the first decision date there are no positions. If a held stock disappears from the member columns, close it. Sizing: new positions are targeted at 1/40 each; held weights are carried at their current drifted value.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review ath-trend-sp500-rane-2026 --match yes` (or `--match no --note "..."`)
