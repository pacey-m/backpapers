# Oil Volatility Timing of Commodity-Currency Futures (`oilvol-fx-timing-alsubaiei-2023`)

- Outcome: **published** on 2026-12-25 (AI-generated, unverified)
- Paper: How does oil market volatility impact mutual fund performance? (Bader Jawid Alsubaiei, Giovanni Calice, Andrew J. Vivian, 2023). https://doi.org/10.1016/j.iref.2023.08.023
- Found by: openalex (`doi:10.1016/j.iref.2023.08.023#oil-volatility-timing-of-commodity-currency-futures`); text used: abstract only (no open full text)
- One of several strategies in this paper: Oil volatility timing of commodity-currency futures: Each month, go long CME Canadian dollar (6C=F) and Mexican peso (6M=F) futures in equal weights when last month's realised volatility of WTI crude (CL=F, signal only) is at or below its 24-month median, and short them when it is above. This applies the same oil volatility signal long-short to oil-linked currencies.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The requested rule needs only daily futures settlement prices for WTI crude, the Canadian dollar and the Mexican peso. It is a loose extension of an abstract-only paper about Saudi mutual funds, so confidence is low.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Compute CL=F returns on its non-missing closes (no forward filling). Drop any return where the current or previous price is not positive. Group returns by calendar year-month up to the decision date. The first month in the price window may be partial: exclude it, and use only the last 24 monthly values. A comparison equal to the median counts as low volatility (long). If 6C=F or 6M=F has no price on the decision date, give it weight 0 and leave the other at its 0.5 weight.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review oilvol-fx-timing-alsubaiei-2023 --match yes` (or `--match no --note "..."`)
