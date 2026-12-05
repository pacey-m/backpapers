# Bitcoin Market Dynamics Index Regime Filter (`btc-market-dynamics-index-elchehimi-2026`)

- Outcome: **published** on 2026-12-05 (AI-generated, unverified)
- Paper: The Behavioral Architecture of Financial Value and Systemic Uncertainty Bitcoin (Mehiedine El Chehimi, 2026). https://doi.org/10.5281/zenodo.24829195
- Found by: openalex (`doi:10.5281/zenodo.24829195`); text used: abstract only (no open full text)
- Model: claude-opus-5-5
- Decision: replicate. Only the abstract is available. It describes a weighted Market Dynamics Index for Bitcoin built from price trend, momentum, volatility, investor behaviour, liquidity and institutional flows. The price-based parts can be computed from daily BTC-USD closes and turned into a long/cash regime rule, so we test that proxy with low confidence.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
The longest lookback is 200 days for the moving average; the volatility median needs 180 + 20 days of history. BTC-USD history starts in 2014, so the full warm-up is available before 2018. Use log returns for volatility and simple close-to-close differences for RSI. If any component cannot be computed because history is short, hold 0. Use a strict inequality (MDI > 0) to go long; an MDI of exactly 0 means cash.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review btc-market-dynamics-index-elchehimi-2026 --match yes` (or `--match no --note "..."`)
