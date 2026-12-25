# January Small-Coin Effect: Smaller Coins versus Bitcoin (`january-small-coin-keim-1983`)

- Outcome: **published** on 2026-12-25 (AI-generated, unverified)
- Paper: Size-related anomalies and stock return seasonality (Donald B. Keim, 1983). https://doi.org/10.1016/0304-405x(83)90025-9
- Found by: openalex (`doi:10.1016/0304-405x(83)90025-9#january-small-coin-effect-in-crypto`); text used: abstract only (no open full text)
- One of several strategies in this paper: January small-coin effect in crypto: Apply the January size rule to crypto: during January only, hold an equal-weight long basket of smaller established coins (LTC-USD, XRP-USD, XLM-USD, DASH-USD, ETC-USD, XMR-USD) against an equal-sized short in BTC-USD, and stay in cash the rest of the year; daily evaluation.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The January size rule can be tested on daily crypto prices by going long smaller established coins and short Bitcoin in January only. It trades a different asset class from the equity size entry, so it adds a distinct return stream, though it is a loose transfer of the paper's idea.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Test the window with d = t + 2 calendar days and d.month == 1. Inside the window, return 'no change' if any position is open; otherwise enter. This also covers a backtest that starts in early January 2018: enter on the first decision date inside the window. Outside the window, return all-zero weights. No price history is needed beyond a valid close on day t. If none of the basket coins has a price, stay flat (do not hold the BTC short alone). If BTC-USD has no price on day t, do not enter that day.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review january-small-coin-keim-1983 --match yes` (or `--match no --note "..."`)
