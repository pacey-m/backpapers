# Share Issuance: Net Repurchasers Minus the Market (`share-issuance-pontiff-2008`)

- Outcome: **published** on 2026-12-25 (AI-generated, unverified)
- Paper: Share Issuance and Cross‐sectional Returns (Jeffrey Pontiff, Artemiza Woodgate, 2008). https://doi.org/10.1111/j.1540-6261.2008.01335.x
- Found by: openalex (`doi:10.1111/j.1540-6261.2008.01335.x`); text used: abstract only (no open full text)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. Share counts are not available, but a long-lived ETF (PKW) holds US firms that have sharply reduced their share count over the past year. Going long that ETF and short the broad market is a loose but tradable test of the low-issuance side of the effect.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Return {'PKW': 1.0, 'VTI': -1.0} on every monthly rebalance date, including the first one, as long as both tickers have a price on that date. If either is missing, hold no position.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review share-issuance-pontiff-2008 --match yes` (or `--match no --note "..."`)
