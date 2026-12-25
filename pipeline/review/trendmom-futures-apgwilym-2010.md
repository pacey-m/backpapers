# Trend-Filtered Momentum on Commodity, Treasury and Currency Futures (`trendmom-futures-apgwilym-2010`)

- Outcome: **published** on 2026-12-25 (AI-generated, unverified)
- Paper: Price and Momentum as Robust Tactical Approaches to Global Equity Investing (Owain ap Gwilym, Andrew Clare, James Seaton, Stephen H. Thomas, 2010). https://doi.org/10.3905/joi.2010.19.3.080
- Found by: openalex (`doi:10.3905/joi.2010.19.3.080#trend-filtered-momentum-on-non-equity-futures`); text used: abstract only (open-access PDF: HTTP 403 for https://joi.pm-research.com/content/iijinvest/19/3/80.full.pdf)
- One of several strategies in this paper: Trend-filtered momentum on non-equity futures: Monthly, rank commodity, Treasury and currency futures (CL=F, NG=F, GC=F, SI=F, HG=F, ZC=F, ZS=F, ZW=F, LE=F, HE=F, ZT=F, ZF=F, ZN=F, ZB=F, 6E=F, 6J=F, 6B=F, 6A=F, 6C=F, 6S=F) on 12-month return and hold the top quarter equally weighted, each only while above its 10-month moving average, otherwise cash.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The rule (12-month momentum ranking plus a 10-month moving-average filter) needs only daily prices, and all the markets are available as futures. Applying it to commodity, Treasury and currency futures gives returns distinct from an equity-market version.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Build the month-end series by grouping the history by calendar month and taking the last non-NaN close of each month; the decision date is the last session of its month. Momentum needs 13 month-end values (current and 12 months back), with no NaN at either endpoint. The 10-month average uses the last 10 month-end values. K = int(math.floor(n_eligible / 4 + 0.5)), at least 1. Use a stable sort so ties follow the instrument list order. Return a weight for every instrument (0 for those not held). If no market is eligible, return all zeros.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review trendmom-futures-apgwilym-2010 --match yes` (or `--match no --note "..."`)
