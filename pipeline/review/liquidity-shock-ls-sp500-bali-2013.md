# Liquidity Shock Long-Short (Roll-Spread Proxy, S&P 500) (`liquidity-shock-ls-sp500-bali-2013`)

- Outcome: **published** on 2026-12-22 (AI-generated, unverified)
- Paper: Liquidity Shocks and Stock Market Reactions (Turan G. Bali, Lin Peng, Yannan Shen, Yi Tang, 2013). https://doi.org/10.1093/rfs/hht074
- Found by: openalex (`doi:10.1093/rfs/hht074`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract describes a long-short portfolio sorted on stock-level liquidity shocks, which can be approximated on S&P 500 members using a price-only Roll spread proxy. Volume-based liquidity measures are not available, so confidence is low.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Weights: long leg sums to +1.0 and short leg to -1.0 (ignore the confused phrasing in the rules; use equal weights within each leg). Need at least 274 sessions of history per stock, else skip it. Use sample covariance (ddof=1) of r_t and r_{t-1} within each 21-session window (20 pairs).

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review liquidity-shock-ls-sp500-bali-2013 --match yes` (or `--match no --note "..."`)
