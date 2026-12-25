# Treasury Lead on Equity and Commodity Futures (`treasury-lead-futures-vardar-2019`)

- Outcome: **published** on 2026-12-25 (AI-generated, unverified)
- Paper: Return and volatility spillovers between Bitcoin and other asset classes in Turkey: Evidence from VAR-BEKK-GARCH approach (Gulin Vardar, Berna Aydoğan, 2019). https://doi.org/10.1108/emjb-10-2018-0066
- Found by: openalex (`doi:10.1108/emjb-10-2018-0066#treasury-lead-on-equity-and-commodity-futures`); text used: abstract only (no open full text)
- One of several strategies in this paper: Treasury lead on equity and commodity futures: Weekly, take the sign of the past week's return of 10-year T-note futures (ZN=F, signal only) and go long (if positive) or short (if negative) an equal-weighted basket of ES=F, NQ=F, CL=F and HG=F with total gross exposure of 100%. It applies the bond-to-risk-asset return lead to other markets.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The requested rule, last week's 10-year Treasury futures return setting the direction of an equity and commodity futures basket, needs only daily futures prices. It differs from the main entry in the instruments traded, and it is a loose extension of the paper's bond-to-Bitcoin return spillover.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Find the previous week's close as the last available ZN=F close dated before the Monday of the decision date's calendar week. Do not use a fixed 5-session lag, because holiday weeks are shorter. Use the ratio of back-adjusted prices. Always return 0 for ZN=F. If no prior-week close or current ZN=F close exists, return zero weights. If a traded future has no price on the decision date, give it zero weight and leave the others at 25% each. Back-adjusted crude prices should be handled through the engine's return-consistent series; do not apply any price-level filter.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review treasury-lead-futures-vardar-2019 --match yes` (or `--match no --note "..."`)
