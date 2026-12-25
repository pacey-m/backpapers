# Monthly Effect in Bond and Commodity Futures (`monthly-effect-futures-ariel-1987`)

- Outcome: **published** on 2026-12-25 (AI-generated, unverified)
- Paper: A monthly effect in stock returns (Robert A. Ariel, 1987). https://doi.org/10.1016/0304-405x(87)90066-3
- Found by: openalex (`doi:10.1016/0304-405x(87)90066-3#monthly-effect-in-bond-and-commodity-futures`); text used: abstract only (no open full text)
- One of several strategies in this paper: Monthly effect in bond and commodity futures: Apply the same window (last session of the month plus the first eight of the next, flat otherwise) to non-equity futures: ZN=F, ZB=F, GC=F, SI=F, HG=F, CL=F, ZC=F and ZS=F, equal notional weights with gross exposure of 100%, decided daily.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The monthly-effect window is a pure calendar rule that can be applied with daily prices to Treasury, metal, energy and grain futures. It trades different markets from the stock-market main entry, so it is not a near-copy.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Build the NYSE holiday calendar by rule with pandas/numpy (Easter by the standard Gregorian computus for Good Friday). Count a session's position within its month from this calendar, not from the price history, so partial history at the start of the window does not matter. s is the second session strictly after t. Return 'no change' when the target is invested and positions are already open. If the target is invested and nothing is held (including the first decision falling mid-window), open the 12.5% weights. If a market lacks a price on t, still give it its 12.5% weight unless it has no price history at all, in which case give it 0 and do not redistribute. Do not use price levels for anything.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review monthly-effect-futures-ariel-1987 --match yes` (or `--match no --note "..."`)
