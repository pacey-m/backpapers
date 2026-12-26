# Cross-Sectional Momentum in Commodity Futures (`commodity-momentum-erb-2006`)

- Outcome: **published** on 2026-12-26 (AI-generated, unverified)
- Paper: The Strategic and Tactical Value of Commodity Futures (Claude B. Erb, Campbell R. Harvey, 2006). https://doi.org/10.2469/faj.v62.n2.4084
- Found by: openalex (`doi:10.2469/faj.v62.n2.4084#commodity-cross-sectional-momentum`); text used: abstract only (no open full text)
- One of several strategies in this paper: Commodity cross-sectional momentum: Each month, rank the commodity futures by their past 12-month return, go long the top third and short the bottom third with equal weights (same commodity futures universe, monthly).
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. A 12-month cross-sectional momentum sort on commodity futures needs only daily futures prices, which the engine provides. It uses a relative past-return signal, separate from the term-structure signal of the main entry.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Build month-end closes from the price window by taking the last non-missing value in each calendar month; the decision date is the latest month-end. Forward-fill gaps of at most 5 sessions for the current price. The 12-month-earlier value is the month-end close of the same calendar month one year before (13 month-end points in all); if it is missing, the future is not eligible. Back-adjusted series are used only through ratios; if a base price is zero or negative, treat that future as ineligible. Return an explicit zero weight for every non-selected future. Sort with a stable sort so ties follow the instruments order.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review commodity-momentum-erb-2006 --match yes` (or `--match no --note "..."`)
