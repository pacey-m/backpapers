# Crypto Time-Series Momentum plus Volatility-Dormancy Breakouts (BTC, ETH) (`crypto-dormant-breakout-tsmom-krol-2026`)

- Outcome: **published** on 2026-12-11 (AI-generated, unverified)
- Paper: Steretic Logic as a Risk Filter for Trend-Following Trading Systems: Gains over Classical Rules and Limits of the Theory (Oleksandr Krol, 2026). https://doi.org/10.5281/zenodo.24969583
- Found by: openalex (`doi:10.5281/zenodo.24969583#crypto-momentum-plus-dormancy-filtered-breakouts`); text used: open-access PDF (https://zenodo.org/records/24969584/files/sl_markets.pdf), read in memory
- One of several strategies in this paper: Crypto momentum plus dormancy-filtered breakouts: The same rules on BTC-USD and ETH-USD: 12-month time-series momentum, plus 55-day breakouts taken only when ATR20/ATR100 <= 0.8, with 2N stops, 20-day opposite-extreme exits and 1% risk per trade, decided daily on the 24/7 crypto calendar. This is the crypto leg of the paper's portfolio, which dominated its post-2018 results.
- Model: claude-opus-5-5
- Decision: replicate. The crypto leg of the paper's momentum-plus-dormancy-filtered-breakout portfolio needs only daily BTC-USD and ETH-USD prices, which the engine provides on its 24/7 crypto calendar. It trades different instruments from the main entry, which covers the non-crypto assets, so its returns should be largely uncorrelated with it.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: 1.03, annual return: 0.231, annual vol: None
- Where: Table 3 (and Table 1), row 'M + TS portfolio', 2018–2026 column: Sharpe 1.03, CAGR 23.1%. This is the five-instrument portfolio (BTC, ETH, gold, S&P 500, WTI) at 1% risk per trade, not the crypto-only leg tested here.

## Notes from extraction to coding
The breakout leg is path-dependent. Rebuild its state deterministically on every call by replaying the rules day by day over the available window: start on the first day with 101 valid ranges, flat. Read the current breakout position from the end of the replay; do not rely on mutable state between calls. Apply the momentum turnover band the same way: replay the momentum weight from the start of the window, starting from the raw weight on the first replay day. The 55-day and 20-day extremes exclude today's close. The dormancy ratio uses ranges up to yesterday, so today's breakout move does not inflate ATR20. Compute N0 for sizing and stops on the entry day. If the stop and channel exits trigger on the same day, simply exit. Treat a zero or NaN ATR as no entry. Return the full target weights every day.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review crypto-dormant-breakout-tsmom-krol-2026 --match yes` (or `--match no --note "..."`)
