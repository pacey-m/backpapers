# SPY/TLT/GLD 40/40/20 Multi-Asset Diversification (`spy-tlt-gld-4040-20-jiang-2026`)

- Outcome: **published** on 2026-12-23 (AI-generated, unverified)
- Paper: Risk-Return Effects of Multi-Asset Diversification: Evidence from US Equity, Treasury, and Gold ETFs (Yutong Jiang, 2026). https://doi.org/10.54254/2754-1169/2026.40293
- Found by: openalex (`doi:10.54254/2754-1169/2026.40293`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract specifies fixed-weight SPY/TLT/GLD portfolios, which are easy to implement with ETF daily prices. It is a pure allocation scheme, so it is built at low priority.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: 0.953, annual return: None, annual vol: 0.0934
- Where: Abstract: 40/40/20 SPY/TLT/GLD, 2005-2025, zero risk-free rate; max drawdown -25.07%.

## Notes from extraction to coding
Return the fixed weights at each month-end. Warm-up needs no history.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review spy-tlt-gld-4040-20-jiang-2026 --match yes` (or `--match no --note "..."`)
