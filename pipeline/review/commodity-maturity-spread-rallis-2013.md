# Commodity Maturity Spread: Long Deferred, Short Front Futures (`commodity-maturity-spread-rallis-2013`)

- Outcome: **published** on 2026-12-26 (AI-generated, unverified)
- Paper: Strategic and Tactical Roles of Enhanced Commodity Indices (Georgios Rallis, Joëlle Miffre, Ana-María Fuertes, 2013). https://doi.org/10.1002/fut.21571
- Found by: openalex (`doi:10.1002/fut.21571#commodity-maturity-spread-deferred-vs-front`); text used: open-access PDF (https://openaccess.city.ac.uk/id/eprint/6419/1/SSRN_JFM3_9Feb2012_FINAL.pdf), read in memory, references and proofs removed (3,517 characters)
- One of several strategies in this paper: Commodity maturity spread (deferred vs front): The paper's maturity-enhanced index hedged with the front-month index: each month, hold an equal-weighted long position in the third contract (for example CL3=F) and an equal short position in the front contract (CL=F) across the available commodity futures. This is a calendar-spread premium with no cross-sectional ranking, rebalanced monthly.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The signal needs only the front and third contract settlement prices of commodity futures, which the engine supplies. A long-deferred, short-front spread isolates a term-structure premium with no ranking, so it is distinct from a long-only or signal-weighted index entry.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: 0.0287, annual vol: None
- Where: Table II, Panel B: annualised arithmetic mean spread of the 3-month maturity-enhanced DJ-UBSCI over the traditional DJ-UBSCI (1991-2008, gross of costs, index weights). The same spread for the S&P-GSCI (1988-2008) is 0.0467. No Sharpe ratio or volatility is reported for the spread itself.

## Notes from extraction to coding
Eligibility uses a non-NaN close on the decision date for both series of a market. If N is 0, return all zeros. Make sure floating-point rounding cannot push the sum of absolute weights above 2, for example by using (1 - 1e-9)/N per leg. Return the full target weights at every month-end, with zeros for ineligible series. The signal needs no lookback, so the first month-end with data is a valid first decision.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review commodity-maturity-spread-rallis-2013 --match yes` (or `--match no --note "..."`)
