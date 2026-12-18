# Classical Technical Indicator Vote Portfolio on BTC (`classical-indicator-vote-btc-urinson-2026`)

- Outcome: **published** on 2026-12-18 (AI-generated, unverified)
- Paper: Searching Classical Technical Indicators with a Genetic Algorithm on BTC/USD: A Methodology Whitepaper on Sample Splitting, Monte Carlo Stress Tests and Overfitting Controls (Mikhail Urinson, 2026). https://doi.org/10.2139/ssrn.7797620
- Found by: ssrn (`doi:10.2139/ssrn.7797620`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract describes a daily BTC/USD rule portfolio built from classical technical indicators. The exact 11 evolved strategies are undisclosed, so I test a standard-parameter ensemble of eight classical indicators on BTC-USD. This is a loose proxy.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Need roughly 60+ days of history; if fewer, hold 0. Wilder RSI uses an exponential moving average with alpha=1/14 over the window. Aroon window includes the current close plus 25 prior closes (26 values). If max==min in the stochastic window, S6=0. Skip trades where the weight change is under 0.05 (still trade when moving to or from exactly 0).

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review classical-indicator-vote-btc-urinson-2026 --match yes` (or `--match no --note "..."`)
