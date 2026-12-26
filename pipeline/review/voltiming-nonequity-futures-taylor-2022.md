# Volatility-Timing Overlay on Non-Equity Futures (`voltiming-nonequity-futures-taylor-2022`)

- Outcome: **published** on 2026-12-26 (AI-generated, unverified)
- Paper: The Determinants of Volatility Timing Performance (Nick J. Taylor, 2022). https://doi.org/10.1093/jjfinec/nbac002
- Found by: openalex (`doi:10.1093/jjfinec/nbac002#volatility-timing-across-non-equity-futures`); text used: abstract only (no open full text)
- One of several strategies in this paper: Volatility timing across non-equity futures: Apply the same monthly timed-minus-static inverse-variance overlay separately to ZN=F, GC=F, CL=F, 6E=F, ZC=F and HG=F futures, giving each market an equal one-sixth share of the portfolio.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The inverse-variance timing overlay needs only daily futures returns, and all six markets are available. It trades bond, metal, energy, currency and grain futures, so it is distinct from an entry on another market.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Group returns by calendar month using only data up to the decision date. Compute returns per market on its own non-missing closes (drop NaNs before pct_change) so gaps do not create NaN or zero returns. The first return in the window has no prior close and is dropped; the 15-return minimum handles partial first months. The 24-month window includes the current month. Return all six weights on every month-end, including zeros.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review voltiming-nonequity-futures-taylor-2022 --match yes` (or `--match no --note "..."`)
