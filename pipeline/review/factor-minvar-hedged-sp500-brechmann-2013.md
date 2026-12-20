# Market-Factor Idiosyncratic-Risk Minimum-Variance Basket, Beta-Hedged (proxy of Vine Copula Market Sector model) (`factor-minvar-hedged-sp500-brechmann-2013`)

- Outcome: **published** on 2026-12-20 (AI-generated, unverified)
- Paper: Risk management with high-dimensional vine copulas: An analysis of the Euro Stoxx 50 (Eike Brechmann, Claudia Czado, 2013). https://doi.org/10.1524/strm.2013.2002
- Found by: openalex (`doi:10.1524/strm.2013.2002`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. Only the abstract was available. It describes a market-sector factor model with GARCH margins and vine copulas used for asset allocation. I implemented a simplified, price-only proxy of the factor-model idea: a minimum-variance basket of S&P 500 stocks ranked by idiosyncratic risk and hedged with SPY. This is a loose proxy, so confidence is low.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Drop stocks with NaN returns in the window. Use SPY only as the hedge; the regression market factor is the equal-weight mean of member returns. If fewer than 30 eligible stocks exist, use all of them. Hedge weight is negative for SPY.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review factor-minvar-hedged-sp500-brechmann-2013 --match yes` (or `--match no --note "..."`)
