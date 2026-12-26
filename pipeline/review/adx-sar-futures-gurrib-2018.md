# Weekly ADX and Parabolic SAR Trend System on Cross-Asset Futures (`adx-sar-futures-gurrib-2018`)

- Outcome: **published** on 2026-12-26 (AI-generated, unverified)
- Paper: Performance of the Average Directional Index as a market timing tool for the most actively traded USD based currency pairs (Ikhlaas Gurrib, 2018). https://doi.org/10.21511/bbs.13(3).2018.06
- Found by: openalex (`doi:10.21511/bbs.13(3).2018.06#adx-and-parabolic-sar-on-cross-asset-futures`); text used: abstract only (open-access PDF: GET https://www.businessperspectives.org/images/pdf/applications/publishing/templates/article/assets/10757/BBS_2018_03_Gurrib.pdf failed: <urlopen error [SSL: CERTIFICATE_VERIFY_FAILED] certificate verify failed: unable to get local issuer certificate (_ssl.c:1087)>)
- One of several strategies in this paper: ADX and Parabolic SAR on cross-asset futures: The same weekly ADX(14) > 25 entry and Parabolic SAR exit, long and short in equal slices, applied to non-currency futures: ES=F, NQ=F, ZN=F, ZB=F, CL=F, NG=F, GC=F, HG=F, ZC=F, ZS=F, ZW=F and LE=F. Weekly highs and lows are built from daily settlement prices.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The ADX entry and Parabolic SAR exit can be computed from weekly bars built from daily futures settlements. Applying it to equity-index, Treasury, energy, metal, grain and livestock futures gives a different return stream from the currency-pair entry.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Recompute the indicators and the position path from the full available window at every decision date; do not keep state between calls. Group daily prices into weeks by ISO week (or W-FRI periods) and drop NaN days per market before grouping. The decision date is the last session of its week, so the latest bar is complete. Index bars from 1 in the rule text: directional movement and TR start at bar 2, the first smoothed values are at bar 15, and the first ADX is at bar 28. The SAR recursion starts at bar 3 after the initialisation at bar 2. In the recursion, 'two previous bars' means t-1 and t-2; at bar 3 these are bars 2 and 1. All comparisons are strict as written (ADX > 25, low < SAR, high > SAR). All calculations are unaffected by rescaling a price series, so back-adjustment does not matter. If a market has no price on the decision date, still use its available bars.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review adx-sar-futures-gurrib-2018 --match yes` (or `--match no --note "..."`)
