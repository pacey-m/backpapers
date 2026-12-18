# Solar-System Gravity Sector Allocation (daily sector-ETF proxy) (`solar-gravity-sector-alloc-khoong-2026`)

- Outcome: **published** on 2026-12-18 (AI-generated, unverified)
- Paper: Solar-System Gravity in Equity Portfolios: A Hierarchical Market-State Allocation Framework (Wei Hao Khoong, 2026). https://doi.org/10.2139/ssrn.7796961
- Found by: ssrn (`doi:10.2139/ssrn.7796961`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract describes a price-based momentum, acceleration and RSI allocation with SPY as the market anchor. Volume candles, intraday bars and industry clusters are not available, so I implemented a daily sector-ETF proxy with low confidence.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Standardization needs about 270 sessions of history, which fits within the 700 available. Treat NaN states as ineligible. Dampening looks at the last 5 sessions including the decision date. Wilder RSI uses an EMA with alpha 1/14.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review solar-gravity-sector-alloc-khoong-2026 --match yes` (or `--match no --note "..."`)
