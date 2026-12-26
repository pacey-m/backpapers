# Volatility-Regime Timing of the Equity Risk Premium (Adaptive Markets) (`adaptive-risk-premium-lo-2012`)

- Outcome: **published** on 2026-12-26 (AI-generated, unverified)
- Paper: Adaptive Markets and the New World Order (corrected May 2012) (Andrew W. Lo, 2012). https://doi.org/10.2469/faj.v68.n2.6
- Found by: openalex (`doi:10.2469/faj.v68.n2.6`); text used: abstract only (no open full text)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The abstract states no explicit rule, but its claim that risk premiums can be negative in some environments can be tested with daily prices by leaving the stock market in high-volatility regimes. This is a loose interpretation, so confidence is low.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use pct_change on the SPY closes, then rolling(21).std() (ddof=1). Drop NaNs and require at least 504 volatility values; take the median of the last 504. A tie with the median counts as invested. No state is needed between decisions.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review adaptive-risk-premium-lo-2012 --match yes` (or `--match no --note "..."`)
