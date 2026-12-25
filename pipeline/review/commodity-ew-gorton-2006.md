# Equally Weighted Commodity Futures Basket (`commodity-ew-gorton-2006`)

- Outcome: **published** on 2026-12-25 (AI-generated, unverified)
- Paper: Facts and Fantasies about Commodity Futures (Gary Gorton, K. Geert Rouwenhorst, 2006). https://doi.org/10.2469/faj.v62.n2.4083
- Found by: openalex (`doi:10.2469/faj.v62.n2.4083`); text used: abstract only (no open full text)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper's core object, a fully collateralized, equally weighted basket of commodity futures rebalanced monthly, can be built directly from the engine's commodity futures. It is a passive long-only allocation with no timing signal.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Prices are back-adjusted, so use them only to test availability, not levels (do not require positive prices). Count history as non-NaN observations in the window. Eligibility: at least one non-NaN price among the last 6 rows (decision date plus 5 before) and at least 21 non-NaN prices overall. Always return explicit weights for all 23 instruments, with 0 for ineligible ones, on every month-end, including the first.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review commodity-ew-gorton-2006 --match yes` (or `--match no --note "..."`)
