# Sector-Neutral Momentum with a Volatility Tilt (Top 25, S&P 500) (`sector-neutral-mom-voltilt-rivet-2026`)

- Outcome: **published** on 2026-12-08 (AI-generated, unverified)
- Paper: Sector-Neutral Momentum with a Volatility Tilt (Alexander Rivet, 2026). https://doi.org/10.2139/ssrn.7714378
- Found by: ssrn (`doi:10.2139/ssrn.7714378`); text used: abstract only (no open full text)
- Model: claude-opus-5-5
- Decision: replicate. The signal (12-1 momentum, demeaned within industries, penalised for high volatility, top 25 held in equal weight) needs only daily prices. It can be tested on the point-in-time S&P 500 universe, with industries approximated by mapping each stock to its most correlated sector ETF.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use a session counter, stored in state or derived from the last rebalance date in the price index, to rebalance on the first call and then every 10th session after it; return 'no change' otherwise. Stocks lacking 253 prior closes or with missing values in the window are excluded from ranking. For the correlation step, drop stocks with any NaN returns in the 252-session window. Compute the volatility quintile threshold with a percentile across the eligible universe. If fewer than 25 stocks are eligible, equal-weight all of them. Break score ties by ticker order for determinism. The sector ETFs must always have weight 0.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review sector-neutral-mom-voltilt-rivet-2026 --match yes` (or `--match no --note "..."`)
