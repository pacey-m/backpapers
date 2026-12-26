# Commodity Basket 12-Month Trend: Long or Short the Whole Complex (`commodity-basket-tsmom-erb-2006`)

- Outcome: **published** on 2026-12-26 (AI-generated, unverified)
- Paper: The Strategic and Tactical Value of Commodity Futures (Claude B. Erb, Campbell R. Harvey, 2006). https://doi.org/10.2469/faj.v62.n2.4084
- Found by: openalex (`doi:10.2469/faj.v62.n2.4084#commodity-basket-time-series-momentum`); text used: abstract only (no open full text)
- One of several strategies in this paper: Commodity basket time-series momentum: Each month, go long an equal-weighted basket of the commodity futures if the basket's past 12-month return is positive and short it otherwise (one market-wide timing signal, monthly).
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The rule needs only commodity futures prices, which the engine has. It is one long-or-short timing call on the whole commodity basket from its own past return, which is a different signal from ranking commodities against each other or sorting on term structure.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use only returns and ratios of the back-adjusted prices. Resample to calendar-month last valid values within the history passed in; the decision date is the current month-end. Do not forward-fill a market across a whole missing month: leave that monthly return as NaN and average the others. A market counts toward N only if it has a price in the current month. A signal of exactly zero means short.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review commodity-basket-tsmom-erb-2006 --match yes` (or `--match no --note "..."`)
