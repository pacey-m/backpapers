# Stock-Bond Futures Timing from Roll Yield with a No-Trade Band (`stockbond-rollyield-band-lynch-2010`)

- Outcome: **failed** on 2026-12-25 (AI-generated, unverified)
- Paper: Multiple Risky Assets, Transaction Costs, and Return Predictability: Allocation Rules and Implications for U.S. Investors (Anthony W. Lynch, Sinan Tan, 2010). https://doi.org/10.1017/s0022109010000360
- Found by: openalex (`doi:10.1017/s0022109010000360#stock-bond-futures-predictability-allocation-with-no-trade-b`); text used: abstract only (no open full text)
- One of several strategies in this paper: Stock-bond futures predictability allocation with no-trade band: Monthly, forecast ES=F and ZN=F returns from each future's own annualised roll yield by predictive regression, hold long-short mean-variance weights (risk aversion 4, gross at most 2) and trade only to the edge of a 0.10 band around the targets.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The abstract describes allocation across two risky assets with predictable returns and proportional costs, which gives a no-trade-region rule that can be tested with daily settlement prices and roll yields of equity-index and Treasury futures. The predictor, assets and parameters are our own assumptions.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Historical roll yields: the regression needs the roll yield at past month-ends. If the engine exposes a roll-yield history up to the decision date, use it. If only the current value can be read, store (month-end date, roll yield) in the strategy object on each call and build the pairs from that store together with the price history. Never read anything dated after the decision date. In that case the first trade comes after 24 stored pairs.

Month-end prices are the last session of each calendar month in the price window. The window holds about 700 sessions, so at most about 32 return pairs are available from prices unless older pairs are stored. Keep stored pairs (with their returns) up to the 60-pair limit only if this is done deterministically; using only the pairs inside the price window is also acceptable.

Residual covariance uses ddof=1. If S is singular or nearly so (determinant <= 1e-12 times the product of the variances), use only its diagonal.

Keep the last set weights in the strategy state. When holding no position because of too few pairs, return zero weights or no change.

## Validation
- Code attempts: 1 (passed on the first try: no)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review stockbond-rollyield-band-lynch-2010 --match yes` (or `--match no --note "..."`)
