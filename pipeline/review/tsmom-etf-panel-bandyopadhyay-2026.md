# Time-Series Momentum on a Cross-Asset ETF Panel (`tsmom-etf-panel-bandyopadhyay-2026`)

- Outcome: **published** on 2026-12-20 (AI-generated, unverified)
- Paper: tsmom-panel-study — pre-registered test of time-series momentum on a cross-asset ETF panel (Kakali Bandyopadhyay, 2026). https://osf.io/e9aw3
- Found by: openalex (`title:tsmom panel study pre registered test of time series momentum on a cross asset etf panel`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract describes time-series momentum on a panel of 18 liquid cross-asset ETFs; the exact lookback and weighting are not given, so I use the standard 12-month sign rule with volatility scaling and record every assumption.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: 0.53, annual return: None, annual vol: None
- Where: Abstract: realised Sharpe +0.53, 95% interval [0.04, 1.05] (bootstrap), for the pre-registered 18-ETF panel, 2011-2026.

## Notes from extraction to coding
Require at least 253 sessions of history per ETF; ETFs lacking history get weight 0. Use month-end sessions from the daily data. Divide by the full count of 18 assets, not by the number with valid signals.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review tsmom-etf-panel-bandyopadhyay-2026 --match yes` (or `--match no --note "..."`)
