# Volatility-Targeted Momentum with Daniel-Moskowitz Crash Warnings (`dm-warning-voltarget-momentum-feng-2026`)

- Outcome: **published** on 2026-12-07 (AI-generated, unverified)
- Paper: Momentum Timing and Leverage: Crash Signals, Exposure Caps, and Portfolio Performance (Xuan Feng, Linghan Huang, Zhuohang Li, 2026). https://doi.org/10.2139/ssrn.7681385
- Found by: ssrn (`doi:10.2139/ssrn.7681385`); text used: abstract only (no open full text)
- Model: claude-opus-5-5
- Decision: replicate. The core idea, a long-short momentum portfolio scaled to a 15% volatility target and cut back when a Daniel-Moskowitz style crash warning fires, needs only daily prices. It can be built on point-in-time S&P 500 members with SPY as the market signal. Only the abstract is available, so every detail is our assumption.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: Abstract only: with a 15% risk target, adding warnings raises the sample Sharpe from 0.362 to 0.460 and cuts the maximum drawdown from 36.8% to 32.2% (2005 to April 2026). Not entered as a verified figure because the specification details are unknown.

## Notes from extraction to coding
At each month-end, form the decile portfolios from stocks with valid prices at t-252 and t-21. For the volatility estimate, rebuild the portfolio as of session t-21 (signal using closes at t-21-252 and t-21-21, i.e. sessions 273 and 42 back) among current-universe stocks with data then. Compute daily leg returns over sessions t-20..t, skipping NaNs within each leg's mean. If the realised volatility is zero, NaN or cannot be computed, use scale 1.0. If SPY has fewer than 505 closes, treat the bear indicator as off. Deciles: n = max(1, floor(0.1 * N)). Ties are broken by ticker order for determinism.

## Validation
- Code attempts: 2 (passed on the first try: no)
- Attempt 1 failed: data_coverage: SP500 prices start 2016-01-04 (Alpaca's free history); lookback 505 reaches back further, so use a lookback of at most 502

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review dm-warning-voltarget-momentum-feng-2026 --match yes` (or `--match no --note "..."`)
