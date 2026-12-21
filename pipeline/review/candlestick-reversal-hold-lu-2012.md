# Two-Day Candlestick Reversal Patterns, Hold Until Opposite Pattern (`candlestick-reversal-hold-lu-2012`)

- Outcome: **published** on 2026-12-21 (AI-generated, unverified)
- Paper: Profitable candlestick trading strategies—The evidence from a new perspective (Tsung‐Hsun Lu, Yung‐Ming Shiu, Tsung‐Chi Liu, 2012). https://doi.org/10.1016/j.rfe.2012.02.001
- Found by: openalex (`doi:10.1016/j.rfe.2012.02.001`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract describes a rule on daily OHLC candlestick patterns (enter on a bullish or bearish two-day reversal pattern and hold until the opposite pattern appears). It can be run on US ETFs with daily bars built from 1-minute data, so I replicate it with assumed pattern definitions.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use the daily bar (open/high/low/close) at the 'close' decision time. Keep per-ETF position state across days; no change when no pattern. Skip an ETF if any of the needed 6 daily bars is missing.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review candlestick-reversal-hold-lu-2012 --match yes` (or `--match no --note "..."`)
