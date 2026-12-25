# January Effect: Hold Small Stocks Only in January (`january-effect-rozeff-1976`)

- Outcome: **published** on 2026-12-25 (AI-generated, unverified)
- Paper: Capital market seasonality: The case of stock returns (Michael S. Rozeff, William R. Kinney, 1976). https://doi.org/10.1016/0304-405x(76)90028-3
- Found by: openalex (`doi:10.1016/0304-405x(76)90028-3`); text used: abstract only (no open full text)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The documented January seasonality is a pure calendar signal that can be tested with daily prices of a liquid ETF. No text was available, so the rule follows the widely known finding and states each assumption.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
The target depends only on the calendar date of session t+2, so compute it statelessly on every call and return the same weight on consecutive days. Apply the holiday rules to the dates after the current date; do not look up future rows in the price data. Unscheduled closures can be ignored. In practice t+2 is in January from the second-to-last December session through the third-to-last January session. On the second-to-last January session, t+2 is the first February session, so the weight becomes 0. The first backtest January (2018) should be entered from the late-December 2017 decision if the engine provides it.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review january-effect-rozeff-1976 --match yes` (or `--match no --note "..."`)
