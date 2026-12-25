# Dividend Yield Timing of US Stocks (`dividend-yield-timing-fama-1989`)

- Outcome: **published** on 2026-12-25 (AI-generated, unverified)
- Paper: Business conditions and expected returns on stocks and bonds (Eugene F. Fama, Kenneth R. French, 1989). https://doi.org/10.1016/0304-405x(89)90095-0
- Found by: openalex (`doi:10.1016/0304-405x(89)90095-0#dividend-yield-timing-of-us-stocks`); text used: abstract only (no open full text)
- One of several strategies in this paper: Dividend yield timing of US stocks: Monthly: estimate the S&P 500 trailing 12-month dividend yield from the gap between the 252-session returns of ^SP500TR and ^GSPC (signals only). Hold SPY when the yield is above its recent median, otherwise cash.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper's dividend-yield predictor of stock returns can be estimated from free daily data as the gap between the S&P 500 total-return and price indices. It is a valuation signal distinct from the main entry, although the trading rule itself is our own construction from the paper's predictive finding.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Align ^SP500TR and ^GSPC by dropping rows where either is missing, before applying the 252-session shift; shift by rows of this aligned series. The median is over daily DY values, not month-end values. Do not forward-fill over long gaps. SPY's weight is 1.0 or 0.0. Return explicit zero weight when out, not 'no change'.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review dividend-yield-timing-fama-1989 --match yes` (or `--match no --note "..."`)
