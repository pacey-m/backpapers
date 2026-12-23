# Filtered 5-Minute Opening-Range Breakout (Four Judges), Sector ETFs (`orb-four-judges-sector-etf-riyansh-2026`)

- Outcome: **published** on 2026-12-23 (AI-generated, unverified)
- Paper: Does the Opening-Range Breakout Survive an Honest Backtest? Evidence from the S&P 500 (Riyansh, 2026). https://doi.org/10.5281/zenodo.23912605
- Found by: openalex (`doi:10.5281/zenodo.23912605`); text used: open-access PDF (https://zenodo.org/records/23912606/files/ORB_Backtest_Paper_Riyansh_Vaid.pdf), read in memory
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The paper's rule is a 5-minute opening-range breakout gated by four daily trend, relative-strength and sector filters, with ATR stops, 1% risk sizing and an end-of-day exit, all of which the intraday engine can express. The engine cannot trade a point-in-time stock universe intraday, so the test uses liquid sector ETFs as a proxy.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: -1.06, annual return: None, annual vol: None
- Where: Abstract and Table 5: final corrected run on 479 S&P 500 stocks, Sharpe -1.06 over 523 weekdays, total return -7.66%. This is the paper's own stock-level specification, not the ETF proxy.

## Notes from extraction to coding
Daily indicators (SMA200, RSI, ATR, 60-day returns, 20-day highs) must use sessions strictly before the current day. The RSI condition needs about 75+14 sessions of history, which fits within the 700-session window. Skip a day if any required history is missing. Do not trade SPY. Sum weights by direction; short weights are negative. A stopped-out ETF stays flat for the rest of the day.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review orb-four-judges-sector-etf-riyansh-2026 --match yes` (or `--match no --note "..."`)
