# Halloween Season in Cyclical Commodity Futures (Long-Short) (`halloween-commodities-bouman-2002`)

- Outcome: **published** on 2026-12-25 (AI-generated, unverified)
- Paper: The Halloween Indicator, “Sell in May and Go Away”: Another Puzzle (Sven Bouman, Ben Jacobsen, 2002). https://doi.org/10.1257/000282802762024683
- Found by: openalex (`doi:10.1257/000282802762024683#halloween-season-on-commodity-futures-long-short`); text used: abstract only (no open full text)
- One of several strategies in this paper: Halloween season on commodity futures (long-short): The same calendar signal applied to economically sensitive commodity futures (CL=F, BZ=F, HG=F, PL=F, PA=F, SI=F): equal-weighted long from November to April and short from May to October, rebalanced monthly.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The calendar rule needs only dates and daily futures prices. Applied long-short to industrial and energy-type commodity futures, it uses different instruments from the paper's equity-market test, so it is not a near-copy of the main entry.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
The signal depends only on the decision date's month: long if month in {10, 11, 12, 1, 2, 3}, short if month in {4, 5, 6, 7, 8, 9}. No price history is needed beyond checking that each future has a non-missing close on the decision date (do not forward-fill from long ago). Return target weights every month so the basket is reset to equal weights. The first decision follows the same rule whatever month it falls in.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review halloween-commodities-bouman-2002 --match yes` (or `--match no --note "..."`)
