# Equal-Weighted Low-Volatility Minus High-Volatility Long-Short (S&P 500) (`lowvol-ew-ls-sp500-li-2014`)

- Outcome: **published** on 2026-12-22 (AI-generated, unverified)
- Paper: The Limits to Arbitrage and the Low-Volatility Anomaly (Xi Li, Rodney N. Sullivan, Luis García‐Feijóo, 2014). https://doi.org/10.2469/faj.v70.n1.3
- Found by: openalex (`doi:10.2469/faj.v70.n1.3`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract describes a low-volatility long-short portfolio (low-risk minus high-risk, equal-weighted) that can be built from daily prices of S&P 500 members. Library has similar low-vol entries, but this one is the equal-weighted, rebalanced-frequently version the paper tests.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Drop stocks with missing data in the 252-day window. Use simple daily returns. Quintile size = floor(n*0.2), at least 1. Weights are zero outside both legs.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review lowvol-ew-ls-sp500-li-2014 --match yes` (or `--match no --note "..."`)
