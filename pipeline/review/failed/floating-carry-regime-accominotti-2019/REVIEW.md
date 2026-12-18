# Floating-Regime G10 Currency Carry Trade (`floating-carry-regime-accominotti-2019`)

- Outcome: **failed** on 2026-12-18 (AI-generated, unverified)
- Paper: Currency Regimes and the Carry Trade (Olivier Accominotti, Jason Cen, David Chambers, Ian W. Marsh, 2019). https://doi.org/10.1017/s002210901900019x
- Found by: openalex (`doi:10.1017/s002210901900019x`); text used: open-access PDF (https://openaccess.city.ac.uk/id/eprint/21718/1/fxregimeRevision-20190210-JFQA-FINAL.pdf), read in memory
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The paper's floating-regime carry trade (linear carry weights, only on currency pairs whose ex-ante volatility is above 4%) can be built from G10 currency pairs and their interest-rate differences, which the engine supplies.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: 0.46, annual return: 0.0711, annual vol: 0.1542
- Where: Table 3, Floating row, after transaction costs, full sample 1919-2017 (before costs: SR 0.61, return 9.38%).

## Notes from extraction to coding
Interest differential sign conventions: pair carry is (base rate - quote rate); convert to currency-vs-USD as described. Volatility EWMA: use weights (1-0.99)*0.99^u on |daily log return|, normalise if history is short; annualise with sqrt(260) and multiply by 100. If the EWMA vol is not computable, treat the currency as floating. The weight on EUR_CHF must always be 0.

## Validation
- Code attempts: 2 (passed on the first try: no)
- Attempt 1 failed: validation: validation did not finish within 900 s; weights() is too slow or never returns
- Attempt 2 failed: validation: validation did not finish within 900 s; weights() is too slow or never returns

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review floating-carry-regime-accominotti-2019 --match yes` (or `--match no --note "..."`)
