# Bitcoin Long/Short Trend Ensemble with Volatility Targeting (`btc-trend-ensemble-putri-2026`)

- Outcome: **published** on 2027-01-02 (AI-generated, unverified)
- Paper: Robust Edge or Backtest Illusion? Out-of-Sample Evidence on Trend-Following Strategies for Bitcoin (Gayatri Putri, Danila Adi Sanjaya, 2026). https://doi.org/10.61996/economy.v4i1.133
- Found by: openalex (`doi:10.61996/economy.v4i1.133`); text used: full text (https://enigma.or.id/index.php/economy/article/download/133/216), read in memory, references and proofs removed (4,705 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper states and tests a trend ensemble on daily Bitcoin whose signals and volatility scaling can all be computed from BTC-USD daily data. I describe its volatility-targeted long/short variant, which differs more from simply holding Bitcoin than the authors' long-only primary version.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: 1.39, annual return: 0.714, annual vol: None
- Where: Table 5, p. 49, row 'Vol-targeted long/short': full sample 2013-2026, net of the paper's costs and funding (CAGR 71.4%, Sharpe 1.39).

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 2.3); our own choice: Trading at the next day's close is set by the engine.
- Rule 2: found in the paper (Section 2.3); our own choice: Scoring a close at or below the average as -1.
- Rule 3: found in the paper (Section 2.3)
- Rule 4: found in the paper (Section 2.3); our own choice: Highs and lows for the channels, excluding today, the mirrored short side, the flat state and same-day reversal.
- Rule 5: found in the paper (Section 2.3)
- Rule 6: found in the paper (Section 2.4); our own choice: Annualisation with 365 days and applying the cap to the multiplier.
- Rule 7: found in the paper (Section 2.4); our own choice: Choosing the long/short variant over the authors' primary long-only one.

## Notes from extraction to coding
Universe is BTC-USD only, rebalance D on the crypto calendar. Take no position until all eight signals are defined (at least 253 closes, for the 252-day momentum). Rebuild the Donchian states deterministically on each call by looping over all history available up to the decision date, starting flat at the first day with a full channel. Order inside each Donchian step: first check the exit of the current state, then, if flat, check entries. A close exactly equal to its moving average counts as -1. Use simple returns and the sample standard deviation for the 30-day volatility; if it is zero or missing, hold zero. Return the target weight every day (no 'no change' days). Weight = mean(signals) * min(0.50 / vol, 2.0).

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review btc-trend-ensemble-putri-2026 --match yes` (or `--match no --note "..."`)
