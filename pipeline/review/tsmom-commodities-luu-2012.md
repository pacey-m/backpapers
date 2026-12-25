# Time-Series Momentum in Commodity Futures (`tsmom-commodities-luu-2012`)

- Outcome: **published** on 2026-12-25 (AI-generated, unverified)
- Paper: Momentum in Government-Bond Markets (Bac Van Luu, Peiyi Yu, 2012). https://doi.org/10.3905/jfi.2012.22.2.072
- Found by: openalex (`doi:10.3905/jfi.2012.22.2.072#time-series-momentum-in-commodity-futures`); text used: abstract only (no open full text)
- One of several strategies in this paper: Time-series momentum in commodity futures: Apply the same 12-month sign rule with inverse-volatility sizing and monthly rebalancing to commodity futures (CL=F, NG=F, GC=F, SI=F, HG=F, ZC=F, ZS=F, ZW=F, LE=F, HE=F, KT=F, YO=F), going long or short each market.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The assigned extension applies a 12-month trend-following sign rule to commodity futures, which the engine supports directly. It trades different markets from the government-bond main entry, although the paper itself does not test commodities.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Take month-end closes by grouping each market's non-missing closes by calendar month and taking the last value; 13 month-end values are needed. Compare by calendar month, so the reference is the month 12 months before the decision month. Compute daily returns on each market's non-missing closes. Use returns and ratios only, never price levels. Return zero weights if no market is eligible. The first decision can be made as soon as the history exists (prices start well before 2018).

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review tsmom-commodities-luu-2012 --match yes` (or `--match no --note "..."`)
