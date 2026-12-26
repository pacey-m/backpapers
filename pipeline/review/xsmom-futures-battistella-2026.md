# Cross-Asset Futures Momentum (Long-Short) (`xsmom-futures-battistella-2026`)

- Outcome: **published** on 2026-12-26 (AI-generated, unverified)
- Paper: Inside Schrödinger’s Box: The Multiverse of Multi-Asset Backtesting (Arnaud Battistella, Jean-Charles Bertrand, Guillaume Coqueret, Nicholas McLoughlin, 2026). https://doi.org/10.3905/jpm.2026.106
- Found by: openalex (`doi:10.3905/jpm.2026.106#cross-asset-momentum-on-futures`); text used: abstract only (no open full text)
- One of several strategies in this paper: Cross-asset momentum on futures: Monthly long-short ranking of equity index, Treasury, energy, metal, grain and livestock futures (ES=F, NQ=F, ZN=F, ZB=F, CL=F, NG=F, GC=F, HG=F, ZC=F, ZS=F, ZW=F, LE=F, HE=F) on their 12-month return: long the top third and short the bottom third, equal weights. This is our assumed version of a momentum signal family, as the abstract does not name the families.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. A cross-sectional momentum ranking needs only daily futures prices, which the engine has. The abstract does not define its signal families, so this is our assumed momentum version and a loose test of the paper.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Resample the daily closes to month-end with the last non-missing value in each calendar month; the signal needs 13 month-end observations including the current one. The decision date is the last session of the month, so the current month's close is that day's close. Use only ratios of the back-adjusted prices. Treat a market as ineligible if either close is missing or non-positive. Compute k with int(round(n / 3)). Sort stably so that ties follow the universe order. Return an explicit zero weight for unselected markets.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review xsmom-futures-battistella-2026 --match yes` (or `--match no --note "..."`)
