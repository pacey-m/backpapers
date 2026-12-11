# Overpriced Stocks on FOMC Announcement Days (`fomc-overpriced-stocks-dong-2026`)

- Outcome: **published** on 2026-12-11 (AI-generated, unverified)
- Paper: <b>FOMC Announcements, Short Selling, and Asset Pricing Anomalies</b> (Xi Dong, Jinfei Sheng, 2026). https://doi.org/10.2139/ssrn.3046036
- Found by: ssrn (`doi:10.2139/ssrn.3046036`); text used: abstract only (no open full text)
- Model: claude-opus-5-5
- Decision: replicate. The paper's main overpricing proxy (short interest) is not in free price data, but its alternative proxy, the short legs of anomalies, includes price-based anomalies such as idiosyncratic volatility, MAX and momentum losers. FOMC dates are a public calendar, so a loose proxy is testable: hold overpriced S&P 500 stocks against SPY on FOMC announcement days.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Locate the dates by session index in the price index. For each FOMC date F that is a session, let i = index of F. The entry decision is at session i-2 and the exit decision at session i-1. If F falls on a non-session day (it should not), use the next session. If the history window does not yet contain F (decisions occur before F), compute the offsets from the NYSE calendar using pandas business days minus known holidays, or more simply: on each date d, check whether the next session after d is the day before F. A robust way: on date d, count NYSE sessions between d and F using pandas' USFederalHolidayCalendar business days; enter when exactly 2 sessions ahead, exit when 1 session ahead. On dates outside these windows, return 'no change' (None). Before the first entry, the portfolio is flat. Members with NaN in the needed windows are dropped. Compute returns as simple pct_change. Decile size = floor(N/10), at least 1. Include FOMC dates beyond 2026 only once they are known; if the list runs out, the strategy simply stays flat.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review fomc-overpriced-stocks-dong-2026 --match yes` (or `--match no --note "..."`)
