# Two Centuries of Trend Following: 5-Month EMA Trend on Futures (`ema-trend-futures-lemperiere-2014`)

- Outcome: **failed** on 2026-12-22 (AI-generated, unverified)
- Paper: Two centuries of trend following (Yves Lempérière, Cyril Deremble, Philip Seager, Marc Potters, Jean‐Philippe Bouchaud, 2014). https://doi.org/10.21314/jois.2014.043
- Found by: openalex (`doi:10.21314/jois.2014.043`); text used: open-access PDF (https://arxiv.org/pdf/1404.3274), read in memory
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The paper defines a simple monthly EMA-based trend signal normalised by volatility, traded as a risk-scaled long/short across stock indices, bonds, currencies and commodities. This maps directly onto CME futures with the engine's monthly rebalance.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: 0.78, annual return: None, annual vol: None
- Where: Table 1, n=5 months, aggregated futures pool since 1960 (SR (T) = 0.78); fictitious P&L without costs.

## Notes from extraction to coding
Use month-end closes only. Back-adjusted prices may be negative or near zero for some series, so compute vol from the absolute monthly price change divided by the average absolute level, or use monthly log returns if prices are positive; if price non-positive, use differences. Skip markets with fewer than 12 monthly observations. Normalise weights so the sum of absolute weights equals 2.0.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review ema-trend-futures-lemperiere-2014 --match yes` (or `--match no --note "..."`)
