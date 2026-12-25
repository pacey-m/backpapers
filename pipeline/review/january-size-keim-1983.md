# January Size Effect: Micro Caps over Large Caps (`january-size-keim-1983`)

- Outcome: **published** on 2026-12-25 (AI-generated, unverified)
- Paper: Size-related anomalies and stock return seasonality (Donald B. Keim, 1983). https://doi.org/10.1016/0304-405x(83)90025-9
- Found by: openalex (`doi:10.1016/0304-405x(83)90025-9`); text used: abstract only (no open full text)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The documented January size effect can be tested as a long small-cap, short large-cap spread held only in January, using liquid ETFs with daily closes.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Get the last weekday of the decision date's month with pandas (for example date + pd.offsets.BMonthEnd(0)), and the penultimate one by subtracting one business day (pd.offsets.BDay(1)). Do not use an exchange holiday calendar or look at later rows. Decide whether a position is held from the engine's current position information. The window logic also covers a backtest that begins mid-January: it enters on the first decision date inside the window. Return 'no change' on all days that need no trade.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review january-size-keim-1983 --match yes` (or `--match no --note "..."`)
