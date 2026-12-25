# January Seasonality in High-Quality Corporate Bonds (`january-corporate-bonds-lavin-2011`)

- Outcome: **published** on 2026-12-25 (AI-generated, unverified)
- Paper: An Empirical Investigation Of The Persistence Of Stock And Bond Return Seasonality (Angeline M. Lavin, 2011). https://doi.org/10.19030/jabr.v16i2.2037
- Found by: openalex (`doi:10.19030/jabr.v16i2.2037#january-seasonality-in-high-quality-corporate-bonds`); text used: abstract only (no open full text)
- One of several strategies in this paper: January seasonality in high-quality corporate bonds: Hold the investment-grade corporate bond ETF LQD only during January (bought at the last December close, sold at the last January close) and stay in cash otherwise. It follows the paper's finding of seasonality in high-quality corporate bonds.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The rule needs only daily LQD prices and the calendar. It trades a different asset class from the stock-market January entry, so it is not a near-copy.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Compute the trigger dates from the calendar (for example with pandas business-day ranges over December or January of the decision date's year), not from the price history, because future sessions are not visible. NYSE has no holidays among the last two weekdays of December or January, so weekdays match sessions there. The target is state-based, so a backtest starting in mid-January enters on its first decision. Return 'no change' when the current holding already matches the target.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review january-corporate-bonds-lavin-2011 --match yes` (or `--match no --note "..."`)
