# Same-Month Seasonality in Commodity Futures (`commodity-same-month-seasonality-heston-2008`)

- Outcome: **published** on 2026-12-25 (AI-generated, unverified)
- Paper: Seasonality in the cross-section of stock returns☆ (Steve Heston, Ronnie Sadka, 2008). https://doi.org/10.1016/j.jfineco.2007.02.003
- Found by: openalex (`doi:10.1016/j.jfineco.2007.02.003#same-month-seasonality-in-commodity-futures`); text used: abstract only (no open full text)
- One of several strategies in this paper: Same-month seasonality in commodity futures: Monthly, rank the commodity futures (CL=F, BZ=F, NG=F, RB=F, HO=F, GC=F, SI=F, HG=F, PL=F, PA=F, ZC=F, ZS=F, ZW=F, KE=F, ZM=F, ZL=F, LE=F, HE=F, GF=F, KT=F, YO=F, CJ=F, TT=F) by their average return in the coming calendar month over the previous one to two years. Go long the top third and short the bottom third, equal-weighted.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. Ranking commodity futures by their past same-calendar-month returns needs only daily futures settlement prices, which the engine has. It applies the paper's seasonal signal to a different asset class from the stock-based main entry, so it is not a near-copy.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Resample each column to calendar month-end using the last non-missing close within that month; do not forward-fill across months with no data. The decision date's month counts as month t. Index months by calendar period (t-11, t-12, t-23, t-24), not by row position, so that gaps do not shift the lags. The history must reach back 25 month-ends (about 525 sessions). Break ties in the signal by ticker order so the result is deterministic. Return a weight of 0 for every non-selected instrument.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review commodity-same-month-seasonality-heston-2008 --match yes` (or `--match no --note "..."`)
