# Mean-Variance Price-of-Risk Timing on Non-Equity Futures (`mvtiming-futures-basak-2010`)

- Outcome: **published** on 2026-12-25 (AI-generated, unverified)
- Paper: Dynamic Mean-Variance Asset Allocation (Suleyman Basak, Georgy Chabakauri, 2010). https://doi.org/10.1093/rfs/hhq028
- Found by: openalex (`doi:10.1093/rfs/hhq028#mean-reverting-price-of-risk-timing-on-non-equity-futures`); text used: abstract only (no open full text)
- One of several strategies in this paper: Mean-reverting price-of-risk timing on non-equity futures: Apply the same filtered price-of-risk and hedging-demand rule monthly to ZN=F, GC=F, CL=F, ZC=F and 6E=F, long or short, with each market's volatility taken from its own past returns, a long-run price of risk near zero and equal risk budgets across markets.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The requested variant needs only daily futures returns: a filtered mean-reverting price of risk and the paper's time-consistent mean-variance rule with its hedging term. It trades non-equity futures long or short, so it is distinct from an equity-market entry. The paper was available only as an abstract, so the calibration is ours.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Compute returns per market on its own non-missing closes. For day index i (0-based in the return series), the lagged volatility uses returns i-63..i-1, so the first filter update is at i = 63 with X = 0 before it. The decision-date sigma used for sizing uses the last 63 returns. The filter is recomputed from scratch on each call from the history window, so no state is kept between calls. Use exact values k = sqrt(1.5) - 1 and lambda_star = sqrt(1.5). Return a weight for all five instruments on every month-end.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review mvtiming-futures-basak-2010 --match yes` (or `--match no --note "..."`)
