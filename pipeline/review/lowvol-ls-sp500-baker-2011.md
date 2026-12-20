# Low-Volatility Minus High-Volatility Long-Short on S&P 500 Stocks (`lowvol-ls-sp500-baker-2011`)

- Outcome: **published** on 2026-12-20 (AI-generated, unverified)
- Paper: Benchmarks as Limits to Arbitrage: Understanding the Low-Volatility Anomaly (Malcolm P. Baker, Brendan O. Bradley, Jeffrey A. Wurgler, 2011). https://doi.org/10.2469/faj.v67.n1.4
- Found by: openalex (`doi:10.2469/faj.v67.n1.4`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. Only the abstract was available. The low-volatility anomaly can be tested directly by sorting S&P 500 members on trailing daily volatility and going long low-volatility stocks against short high-volatility stocks.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use the last 252 daily returns ending on the decision date. Require at least ~240 valid returns, otherwise exclude the stock. The quintile size is floor(n/5), minimum 1. Output weights only for current members; weights for stocks no longer in the index are 0.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review lowvol-ls-sp500-baker-2011 --match yes` (or `--match no --note "..."`)
