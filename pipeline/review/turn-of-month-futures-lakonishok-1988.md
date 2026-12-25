# Turn-of-Month Effect in Non-Equity Futures (`turn-of-month-futures-lakonishok-1988`)

- Outcome: **published** on 2026-12-25 (AI-generated, unverified)
- Paper: Are Seasonal Anomalies Real? A Ninety-Year Perspective (Josef Lakonishok, Seymour Smidt, 1988). https://doi.org/10.1093/rfs/1.4.403
- Found by: openalex (`doi:10.1093/rfs/1.4.403#turn-of-month-across-futures-markets`); text used: abstract only (no open full text)
- One of several strategies in this paper: Turn-of-month across futures markets: Apply the same four-session turn-of-month window as equal-notional long positions in non-equity futures (ZN=F, ZB=F, CL=F, GC=F, HG=F, ZC=F, ZS=F, LE=F, 6E=F, 6J=F), in cash otherwise. Daily rebalancing.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The turn-of-month window is a pure calendar trigger that can be computed from the trading calendar and traded in daily futures. Applying it to bonds, energy, metals, grains, cattle and currencies gives returns distinct from the equity-index main entry.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Build the NYSE calendar inside the code with pandas; do not infer month ends from the price history, which stops at d. Holidays: New Year's Day (moved to Monday if it falls on Sunday; not observed if it falls on Saturday), Martin Luther King Day (third Monday of January), Presidents' Day (third Monday of February), Good Friday (compute Easter arithmetically), Memorial Day (last Monday of May), Juneteenth (from 2022), Independence Day, Labor Day (first Monday of September), Thanksgiving (fourth Thursday of November) and Christmas. Juneteenth, Independence Day and Christmas move to Friday if on Saturday and to Monday if on Sunday. Also treat 2018-12-05 and 2025-01-09 as closed (one-off closures announced in advance).

Generate the calendar far enough past d (at least the following month) to find e and its ordinal from both the start and the end of its month.

Return 'no change' when already invested inside the window. If the first decision falls inside a window with no position, enter immediately. Returning zeros or 'no change' while flat outside the window is equivalent.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review turn-of-month-futures-lakonishok-1988 --match yes` (or `--match no --note "..."`)
