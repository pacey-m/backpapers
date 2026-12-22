# Volatility Premium Proxy from OTC Cross-Section (S&P 500 Long-Short) (`otc-volatility-premium-proxy-ang-2013`)

- Outcome: **published** on 2026-12-22 (AI-generated, unverified)
- Paper: Asset Pricing in the Dark: The Cross-Section of OTC Stocks (Andrew Ang, Assaf A. Shtauber, Paul C. Tetlock, 2013). https://doi.org/10.1093/rfs/hht053
- Found by: openalex (`doi:10.1093/rfs/hht053`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The OTC universe and the illiquidity, value and size sorts are not available from free daily prices. The volatility premium, though, can be proxied with a long-short volatility sort on point-in-time S&P 500 members. Only the abstract was available, so confidence is low.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use pct_change on the adjusted closes in the window. Drop columns with fewer than 200 valid returns in the last 252 sessions. Use 20% of the valid count, with a minimum of 1 name per leg. Weights are 0.5/n_long on the long leg and -0.5/n_short on the short leg.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review otc-volatility-premium-proxy-ang-2013 --match yes` (or `--match no --note "..."`)
