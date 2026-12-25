# VAR Arbitrage Portfolio on Size and Value/Growth Styles (`var-arbitrage-demiguel-2014`)

- Outcome: **published** on 2026-12-25 (AI-generated, unverified)
- Paper: Stock Return Serial Dependence and Out-of-Sample Portfolio Performance (Victor DeMiguel, Francisco J. Nogales, Raman Uppal, 2014). https://doi.org/10.1093/rfs/hhu002
- Found by: openalex (`doi:10.1093/rfs/hhu002`); text used: abstract only (no open full text)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The abstract describes a clear long-short rule: forecast next-period returns of equity portfolios with a vector autoregression on past returns, then go long the above-average forecasts and short the below-average ones. It needs only daily prices and can be tested with size and value/growth ETFs.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use numpy.linalg.lstsq with a design matrix [1, r_{s-1}] (500 x 7) and the six next-day returns as the targets. Drop rows with any missing return before taking the last 501. Return new target weights on every session; do not use 'no change'. The first decision can be made as soon as 501 returns exist (data start 2015, so before 2018).

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review var-arbitrage-demiguel-2014 --match yes` (or `--match no --note "..."`)
