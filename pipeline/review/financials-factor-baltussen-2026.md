# Momentum and Low-Risk Factor Portfolio Within Financial Stocks (`financials-factor-baltussen-2026`)

- Outcome: **published** on 2026-12-07 (AI-generated, unverified)
- Paper: The Omitted Sector: Factor Investing in Financials (Guido Baltussen, Ali Moin, Bart van Vliet, Milan Vidojevic, 2026). https://doi.org/10.3905/jpm.2026.093
- Found by: openalex (`doi:10.3905/jpm.2026.093`); text used: abstract only (no open full text)
- Model: claude-opus-5-5
- Decision: replicate. Only the abstract is available. Its core idea, that factor premiums exist among financial stocks, can be tested through the price-based factors (momentum and low risk) among S&P 500 stocks that behave like financials. Sector membership is not supplied, so it is inferred from co-movement with XLF, which makes this a loose proxy.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Require at least 253 sessions of history; return no positions (all zero) before that. Compute returns with pct_change over the trailing 253 prices and drop stocks with any NaN in the window. If fewer than 75 eligible stocks remain, use all eligible stocks and take floor(n/3) per side. Use the population or sample std consistently, either is fine. Break ties in correlation or score deterministically by ticker name. SPY and XLF must be present in the returned weights at 0.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review financials-factor-baltussen-2026 --match yes` (or `--match no --note "..."`)
