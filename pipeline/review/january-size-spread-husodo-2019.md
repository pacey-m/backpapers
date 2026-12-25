# January Small-Cap Versus Large-Cap Spread (`january-size-spread-husodo-2019`)

- Outcome: **published** on 2026-12-25 (AI-generated, unverified)
- Paper: The Extended Fama-French Three Factor Model : Revisited (Zaäfri A. Husodo, Intan Nurul Awwaliyah, 2019). https://doi.org/10.21002/icmr.v10i2.11181
- Found by: openalex (`doi:10.21002/icmr.v10i2.11181#january-small-minus-big`); text used: abstract only (no open full text)
- One of several strategies in this paper: January small-minus-big: Derived from the paper's January seasonality check on the size factor: during January only, hold IWM long +100% and SPY short -100%, and stay in cash for the other eleven months. Positions are set at the December and January month-ends.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. A January small-minus-big calendar spread can be tested directly with daily prices of a small-cap and a large-cap ETF. The paper only examines January as a robustness check, so this is a loose, derived test.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use only the month of the decision date: month == 12 returns {IWM: 1.0, SPY: -1.0}; any other month returns zero weights for both. No lookback or warm-up is needed beyond having prices for both tickers on the decision date. If the first decision of a backtest is not a December month-end, stay in cash.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review january-size-spread-husodo-2019 --match yes` (or `--match no --note "..."`)
