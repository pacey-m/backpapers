# Variance Risk Premium Covariance Long-Short across Asset Classes (`vrpcov-bali-2016`)

- Outcome: **published** on 2026-12-31 (AI-generated, unverified)
- Paper: Risk, Uncertainty, and Expected Returns (Turan G. Bali, Hao Zhou, 2016). https://doi.org/10.1017/s0022109016000417
- Found by: openalex (`doi:10.1017/s0022109016000417#vrp-covariance-long-short-across-futures`); text used: full text (https://www.federalreserve.gov/pubs/feds/2011/201145/201145pap.pdf), read in memory, references and proofs removed (10,937 characters)
- One of several strategies in this paper: VRP covariance long-short across futures: Each month, rank equity-index, Treasury, energy, metal, grain, livestock and currency futures (for example ES=F, NQ=F, ZN=F, ZB=F, CL=F, NG=F, GC=F, HG=F, ZC=F, ZS=F, LE=F, 6E=F, 6J=F, 6A=F) by their DCC forecast covariance with the S&P 500 variance risk premium (^VIX and ^GSPC as signals). Go long the top third and short the bottom third.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper's signal is the DCC forecast of each asset's covariance with the S&P 500 variance risk premium, with higher covariance predicting higher returns, and it can be computed from daily closes of ETFs, ^VIX and ^GSPC. ETFs stand in for futures because the engine cannot combine a futures universe with the VIX signal.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: 0.08, annual vol: None
- Where: Abstract of the published JFQA version: annualised 8% premium of equity portfolios highly correlated with VRP over minimally correlated ones. This is for US equity portfolios, not the cross-asset ETFs used here. The working paper reports no Sharpe ratio.

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: our own choice: The ETFs, and applying the rule to them; month-end decisions follow the paper's monthly frequency.
- Rule 2: found in the paper (Section 4.1); our own choice: Daily close-to-close returns over 21 sessions instead of five-minute returns; daily series of values.
- Rule 3: found in the paper (Section 2.1); our own choice: Estimation on the rolling window with overlapping daily observations.
- Rule 4: found in the paper (Section 5, step 1); our own choice: Daily sampling over about 700 sessions.
- Rule 5: found in the paper (Section 5.1, eq. (20) and (25)); our own choice: Daily sampling.
- Rule 6: found in the paper (Section 6.1); our own choice: Sort on the VRP covariance alone, terciles, equal weights, 100% per leg.
- Rule 7: found in the paper (Section 7.2)

## What a second reading of the paper found
Sent back for correction before the code was written.

- The entry is to trade futures (e.g. ES=F, ZN=F, CL=F, LE=F, 6E=F), which the engine provides, but the rules trade 23 ETFs and drop livestock and heating oil for lack of ETFs. Rank equity-index, Treasury, energy, metal, grain, livestock and currency futures instead.

## Notes from extraction to coding
Compute simple returns from adjusted closes (pct_change) and do not forward-fill missing values into artificial zero returns. Align each ETF with VRP on their common dates before the DCC step.

VIX is quoted in percent, so VIX^2/12 is in monthly percent squared. Use 100 * log returns for RV.

GARCH: omega > 0, alpha >= 0, beta >= 0, alpha + beta < 1. Initialise the variance at the sample variance of the residuals. Only numpy, pandas and math are allowed, so use a deterministic optimiser, such as variance targeting with a coarse-to-fine grid over (alpha, beta), or a small Nelder-Mead with fixed starting points. Use the same kind of grid for the DCC (a1, a2). Initialise q at qbar for the cross term and 1 for the diagonals, and compute rho = q_iv / sqrt(q_ii * q_vv). qbar is the sample correlation of the standardised residuals.

The VRP series and its GARCH fit are shared by all ETFs, so compute them once per decision date.

Require at least 500 joint daily observations for an ETF to be ranked (our numeric choice). If fewer than 6 ETFs are valid, hold no position. Break ties by ticker order. ^VIX and ^GSPC must always have weight 0.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review vrpcov-bali-2016 --match yes` (or `--match no --note "..."`)
