# Four-Week Relative Momentum in Commodity Futures (`commodity-weekly-momentum-chan-2000`)

- Outcome: **published** on 2026-12-25 (AI-generated, unverified)
- Paper: Profitability of Momentum Strategies in the International Equity Markets (Kalok Chan, Allaudeen Hameed, Wilson H.S. Tong, 2000). https://doi.org/10.2307/2676188
- Found by: openalex (`doi:10.2307/2676188#short-horizon-momentum-in-commodity-futures`); text used: abstract only (no open full text)
- One of several strategies in this paper: Short-horizon momentum in commodity futures: The same four-week relative-return long-short rule, rebalanced weekly, applied to commodity futures (CL=F, BZ=F, NG=F, RB=F, HO=F, GC=F, SI=F, HG=F, PL=F, PA=F, ZC=F, ZS=F, ZW=F, KE=F, ZM=F, ZL=F, LE=F, HE=F, GF=F, KT=F, YO=F, CJ=F, TT=F).
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The four-week relative-strength long-short rule needs only past returns, and the listed commodity futures support it directly. It is a transfer of the paper's stock-index rule to another asset class, so its returns should differ from the main entry.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Build weekly closes from the daily history by taking the last available row of each calendar week (for example, group by the week period ending Friday). The current week is the one containing the decision date. Compare the latest weekly row with the row four weeks before it, so at least 5 weekly rows are needed. Do not forward-fill a market across whole missing weeks: if either endpoint week has no price for it, it is ineligible. Within a week, the last valid price of that market may be used. Weights are computed as deviation / sum(positive deviations), which gives exactly +1 long and -1 short. Guard against floating-point gross exposure slightly above 2, for example by multiplying by 0.9999.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review commodity-weekly-momentum-chan-2000 --match yes` (or `--match no --note "..."`)
