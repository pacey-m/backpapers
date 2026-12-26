# Regime-Filtered Treasuries and Trend-Filtered Crude at Target Volatility (`regime-trend-treasury-crude-wolf-2026`)

- Outcome: **published** on 2026-12-26 (AI-generated, unverified)
- Paper: Regime-Aware Balanced Allocation a Defensive Equity-Gold Strategy for Long-Horizon Investors Based on Volatility Scaling, A Statistical Regime Filter and Gold Trend, 2010-2026 (Luca Wolf, 2026). https://doi.org/10.2139/ssrn.7799980
- Found by: ssrn (`doi:10.2139/ssrn.7799980#regime-and-trend-scaled-treasury-crude-futures`); text used: abstract only (no open full text)
- One of several strategies in this paper: Regime and trend scaled Treasury-crude futures: Apply the same rule to other markets, monthly: a 10%-volatility-scaled long in ZN=F (10-year T-note) halved when a two-state HMM on its returns signals stress, plus a 10%-volatility-scaled long in CL=F (WTI crude) halved when it is below its 200-session average.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The rule needs only daily futures returns for the 10-year T-note and WTI crude. It applies the paper's overlay to two markets the main equity-gold entry does not trade, so its returns should differ. Only the abstract is available, so the details are assumptions.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
HMM: use ZN=F daily simple returns, dropping NaNs. For numerical stability you may multiply returns by 100. Initialise both means at the sample mean, variances at 0.5x and 2x the sample variance, transition matrix [[0.98, 0.02], [0.02, 0.98]] and initial probabilities [0.5, 0.5]. Run scaled forward-backward EM for at most 100 iterations, stopping when the log-likelihood improves by less than 1e-6. Apply a variance floor of 1e-4 times the sample variance. After fitting, identify the stress state as the larger-variance one and take the last scaled forward probability (the filtered value) for it. No random initialisation.

Trend: the 200-session average uses non-NaN CL=F prices. Back-adjusted prices are only meaningful through ratios. If adjusted prices can be zero or negative, skip non-finite returns. The average comparison still works on price differences.

Apply the 1.5 cap before the halving, then the gross cap of 2. If volatility is zero or NaN, set that leg to 0.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review regime-trend-treasury-crude-wolf-2026 --match yes` (or `--match no --note "..."`)
