# Floating-Regime G10 Currency Carry Trade (`floating-carry-g10-accominotti-2019`)

- Outcome: **published** on 2026-12-25 (AI-generated, unverified)
- Paper: Currency Regimes and the Carry Trade (Olivier Accominotti, Jason Cen, David Chambers, Ian W. Marsh, 2019). https://doi.org/10.1017/s002210901900019x
- Found by: openalex (`doi:10.1017/s002210901900019x`); text used: open-access PDF (https://openaccess.city.ac.uk/id/eprint/21718/1/fxregimeRevision-20190210-JFQA-FINAL.pdf), read in memory
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The paper's floating-regime carry trade can be built from G10 currency pairs with their interest-rate differences and a volatility-based regime classification computed from daily FX prices.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: 0.46, annual return: 0.0711, annual vol: 0.1542
- Where: Table 3, Floating row, after transaction costs, full sample 1919-2017 (gross Sharpe 0.61, return 9.38%).

## Notes from extraction to coding
Month-end decision. Compute the effective weights e_i by summing (fd_i - fd_j) over all currencies j (USD included with fd=0) for which the pair (i,j) is floating. Pair (i,j) and (j,i) share the same regime, so e_i is a plain sum over floating counterparties. Convert to USD-pair weights (sign flip for USD_XXX pairs). If the volatility history is shorter than 60 days, treat the pair as floating. Scale sum |w| over the nine traded pairs to 1.5.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review floating-carry-g10-accominotti-2019 --match yes` (or `--match no --note "..."`)
