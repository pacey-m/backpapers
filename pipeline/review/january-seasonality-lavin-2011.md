# January Seasonality in US Stocks (`january-seasonality-lavin-2011`)

- Outcome: **published** on 2026-12-25 (AI-generated, unverified)
- Paper: An Empirical Investigation Of The Persistence Of Stock And Bond Return Seasonality (Angeline M. Lavin, 2011). https://doi.org/10.19030/jabr.v16i2.2037
- Found by: openalex (`doi:10.19030/jabr.v16i2.2037`); text used: abstract only (no open full text)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The abstract finds that January stock returns differ from those of the other eleven months, which gives a calendar rule that can be tested with daily prices of a US stock ETF. Only the abstract is available, so the trading rule and its details are our assumptions.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
No price-based signal and no warm-up are needed; the weight depends only on the decision date. Build the holiday set for the decision date's year and the following year, so that late December sees next January's holidays. Step forward one calendar day at a time until two sessions have been counted, then test whether the second one has month == 1. Return the target on every call (1.0 or 0.0). Unscheduled closures (for example 9 January 2025) do not affect the month boundaries and can be ignored. The publication year 2011 comes from the supplied metadata; the volume and issue numbering suggests an earlier print date, and the later year was kept to stay conservative.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review january-seasonality-lavin-2011 --match yes` (or `--match no --note "..."`)
