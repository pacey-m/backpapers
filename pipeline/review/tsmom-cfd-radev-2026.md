# Retail-CFD Time-Series Momentum on Indices, Commodities and Currencies (`tsmom-cfd-radev-2026`)

- Outcome: **published** on 2026-12-11 (AI-generated, unverified)
- Paper: What Survives at a Retail Broker? Four Published Trading Anomalies Re-tested on CFD Data with Spread, Commission and Overnight Financing (Vladimir Radev, 2026). https://doi.org/10.2139/ssrn.7772040
- Found by: ssrn (`doi:10.2139/ssrn.7772040#time-series-momentum-on-cfd-style-assets`); text used: abstract only (no open full text)
- One of several strategies in this paper: Time-series momentum on CFD-style assets: Each of the multi-asset ETFs (indices, commodities, currencies) is held long or short by the sign of its 12-month return, with inverse-volatility sizing. Monthly rebalance.
- Model: claude-opus-5-5
- Decision: replicate. Time-series momentum (the sign of the 12-month return with inverse-volatility sizing) needs only daily closes and can be tested on liquid ETF proxies for the paper's index, commodity and currency CFDs. Its signal and horizon differ from the paper's main short-term reversal entry and from the turn-of-month entry.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use daily simple returns from adjusted closes. 'Close 252 sessions earlier' means prices.iloc[-253]. Skip ETFs without 253 valid closes or without 63 valid returns. If no ETF has a nonzero signal, return all-zero weights (all cash). Normalise by the sum of absolute raw weights so that gross exposure equals exactly 1.0.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review tsmom-cfd-radev-2026 --match yes` (or `--match no --note "..."`)
