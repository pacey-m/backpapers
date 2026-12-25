# Commodity Futures Momentum (1-Month and 12-1 Month Blend) (`commodity-momentum-doeswijk-2011`)

- Outcome: **published** on 2026-12-25 (AI-generated, unverified)
- Paper: Global Tactical Sector Allocation: A QuantitativeApproach (Ronald Q. Doeswijk, Pim van Vliet, 2011). https://doi.org/10.3905/jpm.2011.38.1.029
- Found by: openalex (`doi:10.3905/jpm.2011.38.1.029#commodity-futures-momentum-1-month-and-12-1`); text used: abstract only (no open full text)
- One of several strategies in this paper: Commodity futures momentum (1-month and 12-1): Apply the paper's two momentum signals cross-sectionally to commodity futures (CL=F, BZ=F, NG=F, RB=F, HO=F, GC=F, SI=F, HG=F, PL=F, PA=F, ZC=F, ZS=F, ZW=F, KE=F, ZM=F, ZL=F, LE=F, HE=F, GF=F, KT=F, YO=F, CJ=F, TT=F): each month, long the top third and short the bottom third for each signal, averaging the two.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper's 1-month and 12-1 momentum signals need only daily prices and can be applied cross-sectionally to commodity futures. This differs from the equity sector entry in both instruments and return source.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Build month-end prices by grouping the history by calendar month and taking the last non-NaN close per market. The decision date is the month-end of month t. A market with no price in any of the 13 months is ineligible. Do not forward-fill across missing months. Break ranking ties by the order of the instruments list (stable sort), so that the top k and bottom k never overlap. Return a weight for every instrument, 0 for those not selected.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review commodity-momentum-doeswijk-2011 --match yes` (or `--match no --note "..."`)
