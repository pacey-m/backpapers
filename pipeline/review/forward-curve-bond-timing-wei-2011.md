# Term-Structure Forecast of Excess Bond Returns (Reverse-Regression Paper) (`forward-curve-bond-timing-wei-2011`)

- Outcome: **published** on 2026-12-21 (AI-generated, unverified)
- Paper: REVERSE REGRESSIONS AND LONG‐HORIZON FORECASTING (Min Wei, Jonathan H. Wright, 2011). https://doi.org/10.1002/jae.1274
- Found by: openalex (`doi:10.1002/jae.1274`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. Only the abstract is available. It describes forecasting excess bond returns from the term structure of forward rates, which can be approximated with Yahoo Treasury-yield index tickers as signals and a Treasury ETF as the traded instrument.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Compute all signals from month-end closes of the yield indices; ^TNX, ^FVX and ^IRX are quoted in percent. Drop NaN rows before computing the factor. If fewer than 250 factor observations are available, hold no position. Weights for the ^ tickers must always be 0.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review forward-curve-bond-timing-wei-2011 --match yes` (or `--match no --note "..."`)
