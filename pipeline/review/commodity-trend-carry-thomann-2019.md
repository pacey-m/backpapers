# Commodity Futures Timing with Agreeing Trend and Carry Signals (`commodity-trend-carry-thomann-2019`)

- Outcome: **published** on 2026-12-25 (AI-generated, unverified)
- Paper: Appendix to 'Factor-Based Tactical Bond Allocation and Interest Rate Risk Management' (Andreas Thomann, 2019). https://papers.ssrn.com/sol3/papers.cfm?abstract_id=3147997
- Found by: openalex (`title:appendix to factor based tactical bond allocation and interest rate risk management#commodity-trend-and-carry-timing`); text used: abstract only (no open full text)
- One of several strategies in this paper: Commodity trend and carry timing: Monthly, for each of CL=F, HG=F, GC=F, NG=F, ZC=F, ZS=F, ZW=F and LE=F, score the sign of the 12-month return and the sign of the roll yield. Go long when both are positive, short when both are negative and stay flat otherwise, with equal notional per market.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The assigned commodity trend-and-carry rule needs only daily futures settlements and roll yields, which the engine provides. It trades commodity futures, so it is distinct from the paper's bond timing on cash-versus-bond decisions.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Month-end closes: take the last available close in each calendar month of the history passed in. The decision date's month is the current month-end, and the comparison is the month-end 12 months before it, so 13 monthly observations are needed. If a market has fewer, or either close or the roll yield is NaN, give it weight 0. Use the ratio of back-adjusted closes only, never price differences or levels. Use the engine's roll yield for the front symbol as of the decision date, with no smoothing. Weights are fixed at ±0.125 and are never renormalised. Return a full target weight for all eight markets on every rebalance date.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review commodity-trend-carry-thomann-2019 --match yes` (or `--match no --note "..."`)
