# Weekly Supertrend 'All Three Up' Size-Index Trend Filter (`weekly-supertrend-allup-agrawal-2026`)

- Outcome: **published** on 2026-12-23 (AI-generated, unverified)
- Paper: Can a Weekly Trend Strategy Beat Buy and Hold on Indian Equity Indices? Evidence from Data Between January 2017 and July 2026 (Ayush Agrawal, 2026). https://doi.org/10.5281/zenodo.23911438
- Found by: openalex (`doi:10.5281/zenodo.23911438`); text used: open-access PDF (https://zenodo.org/records/23911439/files/Agrawal_2026_Weekly_Trend_Strategy_vs_Buy_and_Hold.pdf), read in memory
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The rule needs only index closes: hold large, mid and small caps while all three are above a weekly Supertrend line, otherwise hold cash. It can be tested on US ETF proxies with weekly rebalancing.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: 0.81, annual return: 0.16, annual vol: 0.119
- Where: Appendix D Table D1, Supertrend 35x3 strategy on the three Nifty indices, Jan 2017-Jul 2026 (Sharpe computed against 6% cash).

## Notes from extraction to coding
Resample daily closes to weekly using the last available session of each calendar week. Skip the decision until at least 36 weekly closes exist (35 true ranges for the first ATR), and return no position before that. The Supertrend recursion should be recomputed from scratch on each call over the ~700-session window. On the first valid bar, initialize the final bands to the basic bands and the state to uptrend. If any of the three ETFs lacks data, hold cash.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review weekly-supertrend-allup-agrawal-2026 --match yes` (or `--match no --note "..."`)
