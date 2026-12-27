# G10 Currency Carry: Long Three High Yielders, Short Three Low Yielders (`g10-fx-carry-bartram-2021`)

- Outcome: **published** on 2026-12-27 (AI-generated, unverified)
- Paper: Navigating the Factor Zoo Around the World: An Institutional Investor Perspective (Söhnke M. Bartram, Harald Lohre, Peter F. Pope, Ananthalakshmi Ranganathan, 2021). https://doi.org/10.1007/s11573-021-01035-y
- Found by: openalex (`doi:10.1007/s11573-021-01035-y#g10-fx-carry`); text used: abstract only (open-access PDF: GET https://link.springer.com/content/pdf/10.1007/s11573-021-01035-y.pdf failed: HTTP Error 503: Backend is unhealthy)
- One of several strategies in this paper: G10 FX carry: Rank G10 currencies against USD by interest-rate difference and go long the top three and short the bottom three, equal weight, rebalanced monthly.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. G10 FX carry needs only daily currency rates and interest-rate differences, which the engine supplies. The paper's full text was unavailable, so the standard carry construction is assumed.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Take the sign of the engine's rate difference as base rate minus quote rate (confirm against the engine's definition) and flip it for USD_XXX pairs. Sort by (-foreign_minus_usd, currency code), using the foreign currency code for the tie-break. Gross exposure sits exactly at the limit of 2, so make sure floating-point rounding cannot push the sum of absolute weights above 2 (for example, use 0.333333 per position). Return an explicit zero for unselected pairs. The first decision is the first month-end available, with no warm-up beyond having rate data.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review g10-fx-carry-bartram-2021 --match yes` (or `--match no --note "..."`)
