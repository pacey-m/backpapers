# Share Repurchase Drift: Buyback Firms Minus the Market (`buyback-drift-ikenberry-1995`)

- Outcome: **published** on 2026-12-25 (AI-generated, unverified)
- Paper: Market underreaction to open market share repurchases (David L. Ikenberry, Josef Lakonishok, Theo Vermaelen, 1995). https://doi.org/10.1016/0304-405x(95)00826-z
- Found by: openalex (`doi:10.1016/0304-405x(95)00826-z`); text used: abstract only (open-access PDF: HTTP 403 for https://www.nber.org/papers/w4965.pdf)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. Announcement and share-count data are not available from prices, but the idea that companies buying back their own stock go on to outperform can be tested with a long-standing buyback ETF hedged against the market. It is a loose proxy, so confidence is low.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Return weights {PKW: 1.0, SPY: -1.0} on every monthly rebalance date once both have a valid close; before that, return zero weights. No estimation or beta adjustment.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review buyback-drift-ikenberry-1995 --match yes` (or `--match no --note "..."`)
