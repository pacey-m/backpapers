# G10 FX 3-Month Cross-Sectional Momentum (top 3 / bottom 3 vs USD) (`g10-fx-3m-momentum-gyntelberg-2011`)

- Outcome: **published** on 2026-12-25 (AI-generated, unverified)
- Paper: FX strategies in periods of distress (Jacob Gyntelberg, Andreas Schrimpf, 2011). https://econpapers.repec.org/article/bisbisqtr/1112e.htm
- Found by: openalex (`title:fx strategies in periods of distress#g10-fx-3-month-momentum`); text used: abstract only (no open full text)
- One of several strategies in this paper: G10 FX 3-month momentum: Monthly, rank the nine G10 currencies against USD by trailing 3-month return. Go long the top 3 and short the bottom 3 with equal weights, using G10 currency pairs.
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The 3-month G10 currency momentum rule can be built from daily G10 currency pairs. Its signal (trailing return) differs from the paper's main carry entry, so it is not a near-copy of that entry.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use 63 weekday lookback ending on the decision date. Currency return vs USD: for pairs with USD as quote use price ratio; for USD-base pairs use inverse ratio. Skip the rebalance if fewer than 64 observations are available. Weights on pairs: +0.30 for long EUR/GBP/AUD/NZD pairs, -0.30 to short them; for USD_xxx pairs the sign is reversed (long JPY = -0.30 on USD_JPY).

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review g10-fx-3m-momentum-gyntelberg-2011 --match yes` (or `--match no --note "..."`)
