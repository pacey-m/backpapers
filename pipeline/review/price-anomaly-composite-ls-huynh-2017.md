# Price-Based Anomaly Composite Long-Short (Momentum + Low Volatility) (`price-anomaly-composite-ls-huynh-2017`)

- Outcome: **published** on 2026-12-19 (AI-generated, unverified)
- Paper: Explaining Anomalies in Australia with a Five‐factor Asset Pricing Model (Thanh Huynh, 2017). https://doi.org/10.1111/irfi.12125
- Found by: openalex (`doi:10.1111/irfi.12125`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The paper studies long-short anomaly spreads in Australian stocks. Only the price-based anomalies (momentum, low volatility) can be built from free daily prices, so I implement a price-only composite on the point-in-time S&P 500 from the abstract alone.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use rank(pct=True) for the ranks and ignore NaNs. If fewer than 50 eligible stocks, hold no positions. Quintile size = floor(n/5).

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review price-anomaly-composite-ls-huynh-2017 --match yes` (or `--match no --note "..."`)
