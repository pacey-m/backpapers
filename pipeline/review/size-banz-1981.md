# Size Effect: Micro Caps versus Mega Caps, Beta-Neutral (`size-banz-1981`)

- Outcome: **published** on 2026-12-25 (AI-generated, unverified)
- Paper: The relationship between return and market value of common stocks (Rolf W. Banz, 1981). https://doi.org/10.1016/0304-405x(81)90018-0
- Found by: openalex (`doi:10.1016/0304-405x(81)90018-0`); text used: abstract only (no open full text)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The size effect can be tested as a small-minus-large spread using a micro-cap ETF against a mega-cap ETF, with daily prices only. The engine has no market capitalisation data, so individual stocks cannot be sorted by size.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Month-end closes are the last available close in each calendar month; on the rebalance date the current month counts as completed. Use sample covariance and variance with the same degrees of freedom on the 24 aligned monthly returns. If beta(OEF) is zero or negative, or any value is NaN, return zero weights. Return weights for all three tickers, with SPY at 0.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review size-banz-1981 --match yes` (or `--match no --note "..."`)
