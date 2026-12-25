# Sell in May on Cyclical Commodity Futures (`sell-in-may-cyclical-commodities-pavlova-2022`)

- Outcome: **published** on 2026-12-25 (AI-generated, unverified)
- Paper: The Sell-in-May effect in ESG indices (Ivelina Pavlova, Jeff Whitworth, Maria Eugenia De Boyrie, 2022). https://doi.org/10.1108/mf-12-2021-0590
- Found by: openalex (`doi:10.1108/mf-12-2021-0590#sell-in-may-on-cyclical-commodity-futures`); text used: abstract only (no open full text)
- One of several strategies in this paper: Sell in May on cyclical commodity futures: Apply the same calendar rule to economically sensitive commodity futures (CL=F, BZ=F, HG=F, PL=F, PA=F, SI=F) in equal weights: long from November through April and flat from May through October, rebalanced monthly.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The calendar rule needs only the date and daily futures settlement prices. Applying it to cyclical commodity futures uses different instruments and a different asset class from the ESG equity main entry.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
The signal depends only on the decision date: next_month = date.month % 12 + 1, and the basket is invested if next_month is in {11, 12, 1, 2, 3, 4}. So the October month-end decision enters and the April month-end decision exits. In flat months return explicit zero weights, not 'no change'. The first decision follows the same rule, so a start in mid-season is invested immediately. No price history is needed for the signal. If a market has no price on the decision date, give it zero weight and leave the others at 1/6.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review sell-in-may-cyclical-commodities-pavlova-2022 --match yes` (or `--match no --note "..."`)
