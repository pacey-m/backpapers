# Country ETF Volatility Target and Trend Filter with a Monthly Treasury Refuge (v7m) (`v7m-trend-vol-refuge-soberon-2026`)

- Outcome: **failed** on 2027-01-02 (AI-generated, unverified)
- Paper: Protecting an S&P 500 Investment in the Currency You Spend: Out-of-Sample Tests of Volatility, Trend and Local-Rate Rules across 31 Currencies (Guillermo Soberón, 2026). https://doi.org/10.5281/zenodo.25406056
- Found by: openalex (`doi:10.5281/zenodo.25406056#dollar-trend-and-volatility-rule-with-a-treasury-refuge-v7m`); text used: full text (https://zenodo.org/records/25406164/files/Soberon_2026_Protecting_SP500_in_the_currency_you_spend.pdf), read in memory, references and proofs removed (3,402 characters)
- One of several strategies in this paper: Dollar trend and volatility rule with a Treasury refuge (v7m): Monthly GARCH 15% volatility target (30-100%) with a 210-day trend filter on each of many country equity ETFs. The remainder goes to IEF when IEF is above its own 210-day average at the monthly review, otherwise to cash.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper defines v7m (the v7us rule with the Treasury signal read only at the monthly review) and ran a registered test of it on 15 previously unused single-country ETFs. All of them are available in daily data, as is IEF.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: 0.262, annual return: 0.0464, annual vol: None
- Where: v7m on the 15 untouched markets, drift engine, 0.05% slippage. Sharpe is the median excess-return Sharpe ratio (Table 3.2 and Section 5, Weight drift and inference). Annual return is the median CAGR (Table 5.3). Both are medians of single-market results, not the figures of a combined portfolio.

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 5, fresh out-of-sample test of the monthly bond signal); our own choice: Holding the 15 separately tested accounts in one portfolio with equal starting capital and no transfers between them.
- Rule 2: found in the paper (Appendix B, Volatility forecast)
- Rule 3: found in the paper (Section 4.1, Monthly volatility targeting (v5))
- Rule 4: found in the paper (Appendix B, Target exposure and band)
- Rule 5: found in the paper (Section 5, The rule)
- Rule 6: found in the paper (Appendix B, Target exposure and band)
- Rule 7: found in the paper (Section 5, The rule); our own choice: BIL as the T-bill holding. The monthly-only reading of the signal is stated in Table 1 and Section 5.
- Rule 8: found in the paper (Section 3, Engines); our own choice: On a bond signal change, moving each sleeve's whole refuge holding while leaving its ETF holding untouched is our reading of the paper's bond-only switch.
- Rule 9: found in the paper (Section 3, Execution); our own choice: Filling at the next close, and expressing untraded holdings as drifted weights of the combined portfolio.

## What a second reading of the paper found
Sent back for correction before the code was written.

- Rules reset every sleeve to target/15 at each monthly review. The paper lets holdings drift and trades only when the rule changes a target. Instead, carry drifted weights computed from prices: reset only sleeves whose target changed, move non-equity holdings when the bond signal flips, and otherwise return no change. (the paper: "no trade brings it back unless the target itself changes")

## Notes from extraction to coding
Use rebalance D and ask for all history. Act only when the current date's month differs from the previous session's month; return no change otherwise.

The targets (because of the 0.20 band) and the drifted holdings depend on the past, so replay every review in order from the first one where all 15 ETFs have 1,000 returns, or cache the state deterministically. That first review is the strategy's first trade. Each sleeve starts from a target of 1.00 and 1/15 of NAV, so a candidate within 0.20 of 1.00 leaves it fully in its ETF.

Replay of holdings:
- Keep, for each sleeve, ETF units and refuge units (the refuge is IEF or BIL).
- A decision made at close T takes effect at the close of the next session T+1. Until then the old holdings drift. At T+1, set units = decided weight * NAV(T+1) / price(T+1), with each sleeve keeping its own share of the summed refuge weight. Ignore trading costs in the replay.
- At a review, each sleeve's value S_i is its ETF units times price plus its refuge units times price.
- If its target changed, the desired ETF value is target * S_i and the refuge value is (1 - target) * S_i.
- Otherwise the ETF value stays at its drifted value, and the refuge value stays too, moving to the other refuge instrument if the bond signal changed.
- Returned weights are desired values divided by the sum of all S_i.
- Return no change if no target changed and the bond signal did not change.

GARCH should mimic the arch package defaults:
- The model is r_t = mu + e_t, with h_t = omega + alpha*e_{t-1}^2 + beta*h_{t-1}.
- Constraints are omega > 0, alpha >= 0, beta >= 0 and alpha + beta < 1.
- Initialise the variance with a backcast: an exponentially weighted average (decay 0.94) of the first 75 squared residuals.
- Forecast h_{T+1} = omega + alpha*e_T^2 + beta*h_T, then h_{T+k} = omega + (alpha+beta)*h_{T+k-1} for k = 2..21.
- Use a deterministic optimiser such as Nelder-Mead or a bounded quasi-Newton written in numpy, with fixed starting values.

The moving-average comparisons are strict: equity is cut only if close < SMA, and IEF is chosen only if close > SMA. Use a small tolerance (1e-12) in the band test so that a difference of exactly 0.20 trades.

If an ETF has missing prices on a date, carry the last close forward.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review v7m-trend-vol-refuge-soberon-2026 --match yes` (or `--match no --note "..."`)
