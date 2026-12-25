# Sales-to-Price Value Spread (Revenue-Weighted vs Cap-Weighted) (`sales-price-barbee-1996`)

- Outcome: **published** on 2026-12-25 (AI-generated, unverified)
- Paper: Do Sales–Price and Debt–Equity Explain Stock Returns Better than Book–Market and Firm Size? (William C. Barbee, Sandip Mukherji, Gary A. Raines, 1996). https://doi.org/10.2469/faj.v52.n2.1980
- Found by: openalex (`doi:10.2469/faj.v52.n2.1980`); text used: abstract only (no open full text)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The sales-to-price signal needs accounting data, but S&P revenue-weighted ETFs tilt the same index members towards high sales relative to price. Holding them against their cap-weighted counterparts gives a loose but testable long-short proxy from daily prices.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Return the same fixed weights on every month-end: RWL, RWK, RWJ = +1/3 each and SPY, MDY, IJR = -1/3 each. No lookback is needed. If any of the six has no price on the decision date, return all zeros, so that a long leg is never held without its matching short. Make sure floating-point rounding does not push the sum of absolute weights above 2.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review sales-price-barbee-1996 --match yes` (or `--match no --note "..."`)
