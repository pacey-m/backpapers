# Equity-Bitcoin Cointegration Error-Correction Trade (`equity-crypto-coint-ecm-jiang-2022`)

- Outcome: **published** on 2026-12-23 (AI-generated, unverified)
- Paper: Macroeconomic fundamentals and cryptocurrency prices: A common trend approach (Xiaoquan Jiang, Iván M. Rodríguez, Qianying Zhang, 2022). https://doi.org/10.1111/fima.12412
- Found by: openalex (`doi:10.1111/fima.12412`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract only says equity and crypto prices share a common fundamental, with deviations from it explaining prices. The closest tradable idea is a cointegration error-correction rule between Bitcoin and US equities, which can be built from free daily prices. Details are our assumptions.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Hold state per position. Use the 250 most recent sessions where both series are valid. If the residual standard deviation is zero or the data are missing, hold the current position unchanged. GBTC history may start later than SPY; stay flat until 250 valid joint observations exist.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review equity-crypto-coint-ecm-jiang-2022 --match yes` (or `--match no --note "..."`)
