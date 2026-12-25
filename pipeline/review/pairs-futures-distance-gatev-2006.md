# Distance-Method Pairs Trading on Futures Sectors (`pairs-futures-distance-gatev-2006`)

- Outcome: **published** on 2026-12-25 (AI-generated, unverified)
- Paper: Pairs Trading: Performance of a Relative-Value Arbitrage Rule (Evan Gatev, William Nelson Goetzmann, K. Geert Rouwenhorst, 2006). https://doi.org/10.1093/rfs/hhj020
- Found by: openalex (`doi:10.1093/rfs/hhj020#futures-pairs-trading`); text used: abstract only (no open full text)
- One of several strategies in this paper: Futures pairs trading: The same distance rule on futures: 12-month formation, the closest few pairs among equity-index (ES=F, NQ=F, RTY=F, YM=F), Treasury (ZT=F, ZF=F, ZN=F, ZB=F), energy (CL=F, BZ=F, RB=F, HO=F), metal (GC=F, SI=F, HG=F, PL=F) and grain (ZC=F, ZS=F, ZW=F, KE=F, ZM=F, ZL=F) markets, entered at a 2-sigma gap in cumulative-return indices and exited at convergence, checked daily.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The distance-based pairs rule needs only daily prices, so it can be applied directly to futures. It trades spreads within futures sectors, so its returns should differ from a stock pairs entry.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
The function can be stateless: on each call, rebuild all six cohorts from the price history (about 400 sessions are needed: 252 formation plus up to about 7 months). Compute open positions at t and at t-1 the same way. The t-1 set uses the cohorts that were active at t-1, based on t-1's month. Return no change if the two sets are equal. A cohort is identified by its formation date F.

Forward-fill isolated missing closes before computing returns. A market with no price at or before the first session of the formation window is ineligible for that cohort. A cohort with fewer than 252 sessions of history before F contributes nothing, and the 1/30 sizing does not change.

Use only returns, never price levels, because prices are back-adjusted. Break ties in pair selection by the order of markets listed in the sector. The spread is first minus second in that order. If sigma is 0 or not finite, skip the pair. A pair cannot close and reopen on the same session.

On the first decision, if the set of open positions is unchanged from t-1 but the portfolio holds nothing and positions are open, set the target weights anyway, if the engine interface lets you see current holdings.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review pairs-futures-distance-gatev-2006 --match yes` (or `--match no --note "..."`)
