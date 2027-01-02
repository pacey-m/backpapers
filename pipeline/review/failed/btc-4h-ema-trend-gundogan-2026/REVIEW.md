# Four-Hour Bitcoin EMA Crossover with Walk-Forward Re-fitting (`btc-4h-ema-trend-gundogan-2026`)

- Outcome: **failed** on 2027-01-02 (AI-generated, unverified)
- Paper: Surviving the Fee Wall: A Deflated-Sharpe, Overfitting-Aware Benchmark of Retail Algorithmic Trading Strategies for Sub-$5,000 Accounts (Dogukan Ali Gundogan, 2026). https://doi.org/10.5281/zenodo.21187189
- Found by: openalex (`doi:10.5281/zenodo.21187189#4h-ema-crossover-trend-on-btc`); text used: full text (https://zenodo.org/records/21187190/files/topic-what-algorithmic-trading-strategies-are-2774ea.pdf), read in memory, references and proofs removed (3,465 characters)
- One of several strategies in this paper: 4h EMA-crossover trend on BTC: The paper's crypto lane winner: an EMA-crossover trend rule on 4-hour BTC bars, long or cash with volatility targeting, with parameters re-fitted every two months by anchored (expanding-window) walk-forward.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper states a long-or-cash 4-hour EMA-crossover rule on BTC with volatility targeting and walk-forward re-fitting, and reports its result; it can be built from hourly Coinbase BTC-USD data. It differs from the QQQ entry in asset and horizon, so it is not a near-copy, but several details are our choice.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: 0.315, annual vol: None
- Where: Table 2, Trend-following BTC row, 10 bps retail preset: out-of-sample net CAGR 31.5% (max drawdown -35.4%), on synthetic data. No overall Sharpe ratio is given for this lane; the only Sharpe quoted is -1.08 for the 2022-like bear regime.

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 6, Lane winners); our own choice: UTC bar boundaries, building the bars from hourly data and the decision times
- Rule 2: found in the paper (Table 1, trend-following search space); our own choice: How the band is applied, the exit at the crossover, the initial cash state and the smoothing constant
- Rule 3: found in the paper (Section 4, strategy layer); our own choice: The 180-bar standard deviation window and the weight formula; the cap of 1 follows the paper's leverage cap
- Rule 4: found in the paper (Section 1, contribution 3; also the cost model in Section 3); our own choice: A fixed $5,000 equity, skipping the smaller order, and measuring the change against the last ordered weight
- Rule 5: found in the paper (Section 3, objective and walk-forward); our own choice: Calendar alignment of the re-fit dates and anchoring at 2016
- Rule 6: found in the paper (Table 1, trend-following search space); our own choice: Seeded random search with one fixed candidate set instead of the TPE sampler
- Rule 7: found in the paper (Section 3, equation (3)); our own choice: Total deduction of 0.10% per unit of turnover, with no separate slippage

## What a second reading of the paper found
Sent back for correction before the code was written.

- Rules resize the position at every 4-hour decision, however small the change. The paper's cost model requires crypto orders of at least $10 on a $5,000 account. Skip changes below 0.2% of equity (keeping the previous weight), in live decisions and in candidate ranking. (the paper: "order notional ≥ $10 (crypto), integer day-trade count ≤ 3")

## Notes from extraction to coding
Use 60-minute BTC-USD bars and aggregate them to 4-hour closes (the close of the last hourly bar in each UTC block). Check whether bar timestamps mark the start or the end of the bar so that no incomplete block is used. If a block has missing hours, use its last available close; if it is wholly missing, skip it.

The function needs all intraday history since 2016 (expanding window) for both the fitting and the EMAs. Compute the EMAs with pandas ewm(span=..., adjust=False) from the first bar.

The long/cash state must be recomputed from history under the current settings, not carried over from earlier calls: set 1 where the entry condition holds, 0 where the exit condition holds, forward-fill, and fill the start with 0. After a re-fit, the state is the one the new settings imply.

Minimum order: when the change from the last ordered weight is below 0.002, return 'no change'. Do not return the old weight again, because that could trade away the price drift with an order under $10. The last ordered weight is carried across re-fits. It starts at 0 at the first decision of the run; keep it consistent with what the engine actually holds, so that a run never assumes a position it did not order. In candidate ranking, apply the same filter bar by bar (a sequential loop), starting at 0. The filter also applies to exits.

Draw candidates with numpy.random.default_rng(42): fast = round(exp(U(ln 5, ln 50))), slow = round(exp(U(ln 20, ln 200))). Redraw the pair until slow > 2 × fast. Then draw the volatility target and the band. Keep drawing until there are 50 candidates.

The weight is 0 until 180 returns exist. A candidate whose net returns have zero standard deviation is ignored; if all are ignored, hold cash. On ties take the first candidate. Cache the fitted settings by re-fit period, and make sure the fit uses only bars that closed at or before 00:00 UTC on the re-fit date.

Because real Bitcoin volatility is far above the 5-20% targets, weights will usually be well below 1. This follows the paper's ranges, so do not rescale them.

## Validation
- Code attempts: 1 (passed on the first try: no)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review btc-4h-ema-trend-gundogan-2026 --match yes` (or `--match no --note "..."`)
