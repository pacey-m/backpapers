# Gold Momentum Signal on Commodity Currencies (`gold-signal-commodity-fx-ranson-2016`)

- Outcome: **published** on 2026-12-25 (AI-generated, unverified)
- Paper: Some Empirical Foundations for Tactical Asset Allocation (R. David Ranson, 2016). https://doi.org/10.3905/jwm.2016.19.3.062
- Found by: openalex (`doi:10.3905/jwm.2016.19.3.062#gold-signal-on-g10-currencies`); text used: abstract only (no open full text)
- One of several strategies in this paper: Gold signal on G10 currencies: Monthly: if gold (GLD, signal only) rose over 12 months, go long AUD_USD, NZD_USD and short USD_CAD and USD_NOK (long commodity currencies against the dollar) in equal weights; if it fell, take the opposite positions.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The gold-price signal needs only daily prices and can be applied to commodity currencies using CME futures. Currency futures are used because a currency-pair universe cannot include a gold price series.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Month-end closes are the last available close of each calendar month in the history passed in, with the decision date as the current month-end. The signal compares element [-1] with element [-13] of that monthly series. If GC=F is missing at either point, return zero weights. If one currency future has no price on the decision date, give it weight 0 and keep the others at 1/3 without rescaling.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review gold-signal-commodity-fx-ranson-2016 --match yes` (or `--match no --note "..."`)
