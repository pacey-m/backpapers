# Volatility-Regime-Gated Momentum/Reversal Long-Short on S&P 500 Stocks (`regime-gated-mom-rev-sp500-wang-2026`)

- Outcome: **failed** on 2026-12-18 (AI-generated, unverified)
- Paper: Multi-Agent Quantitative Investment Strategies (Yile Wang, Mingyu Fan, 2026). https://doi.org/10.20944/preprints202611.3057.v1
- Found by: openalex (`doi:10.20944/preprints202611.3057.v1`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. Only the abstract is available. It describes a volatility-regime gate that blends signal agents for stocks and compares the result with equal weighting. I implemented the closest price-only version on point-in-time S&P 500 stocks, using a gate that switches between a momentum agent and a reversal agent.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use trading-day offsets: 21 sessions = ~1 month, 252 = ~12 months. SPY vol history needs about 521 sessions; if fewer are available, hold no positions. Quintile size = floor(n/5), at least 1. Rank ties broken arbitrarily but deterministically.

## Validation
- Code attempts: 2 (passed on the first try: no)
- Attempt 1 failed: data_coverage: SP500 prices start 2016-01-04 (Alpaca's free history); lookback 522 reaches back further, so use a lookback of at most 502

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review regime-gated-mom-rev-sp500-wang-2026 --match yes` (or `--match no --note "..."`)
