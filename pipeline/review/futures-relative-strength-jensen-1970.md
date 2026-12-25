# Relative Strength Across Futures Markets with a Cast-Out Rank (`futures-relative-strength-jensen-1970`)

- Outcome: **published** on 2026-12-25 (AI-generated, unverified)
- Paper: RANDOM WALKS AND TECHNICAL THEORIES: SOME ADDITIONAL EVIDENCE (Michael C. Jensen, George A. Benington, 1970). https://doi.org/10.1111/j.1540-6261.1970.tb00671.x
- Found by: openalex (`doi:10.1111/j.1540-6261.1970.tb00671.x#relative-strength-across-futures-markets`); text used: abstract only (no open full text)
- One of several strategies in this paper: Relative strength across futures markets: Weekly, rank futures on equity indices, Treasuries, energy, metals, grains, livestock and currencies (for example ES=F, NQ=F, ZN=F, ZB=F, CL=F, NG=F, GC=F, HG=F, ZC=F, ZS=F, ZW=F, LE=F, HE=F, 6E=F, 6J=F, 6A=F) by the current back-adjusted price over its 27-week average. Go long the strongest group and short the weakest, with a cast-out rank before a position is replaced.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The relative strength rule (price over its 27-week average, with a cast-out rank) needs only daily closes and can be applied to liquid futures across asset classes. It uses different instruments from the main entry, and only the abstract-level metadata was available, so the details are documented assumptions.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Weekly prices: take the last available close of each calendar week from the daily history (the current decision date closes the current week), then use the last 27. Holdings state: treat a market as held long or short from the sign of its current position as given by the engine. If the engine does not expose positions, rebuild the state deterministically by replaying the weekly rule over the weekly history in the window, starting from an empty book at the first week with 27 weekly prices. Forward-fill a missing close on a market holiday. A market cannot end up in both books, since C = 3G when N = 16. For smaller N, if G is 0 hold nothing, and exclude any market already in the long book when filling the short book. Return full target weights every week, with zeros for unheld markets.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review futures-relative-strength-jensen-1970 --match yes` (or `--match no --note "..."`)
