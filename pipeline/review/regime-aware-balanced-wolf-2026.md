# Regime-Aware Balanced Nasdaq-Gold Allocation (`regime-aware-balanced-wolf-2026`)

- Outcome: **published** on 2026-12-26 (AI-generated, unverified)
- Paper: Regime-Aware Balanced Allocation a Defensive Equity-Gold Strategy for Long-Horizon Investors Based on Volatility Scaling, A Statistical Regime Filter and Gold Trend, 2010-2026 (Luca Wolf, 2026). https://doi.org/10.2139/ssrn.7799980
- Found by: ssrn (`doi:10.2139/ssrn.7799980`); text used: abstract only (no open full text)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The rule needs only daily prices of Nasdaq-100 and gold futures, and its volatility scaling, two-state regime filter and gold trend filter can all be computed with numpy. Only the abstract is available, so the parameters are our own assumptions.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: 0.81, annual return: 0.07, annual vol: 0.094
- Where: Abstract. The Sharpe ratio of 0.81 is for the 2020-2026 out-of-sample period (0.74 in the development period). The 7.0% annual excess return over cash and 9.4% volatility are for the full December 2010 to November 2026 sample.

## Notes from extraction to coding
HMM: use a scaled forward-backward Baum-Welch with deterministic initialisation: both means equal to the sample mean, variances 0.5x and 2.5x the sample variance, transition matrix diagonal 0.95, initial probabilities 0.5/0.5. Run at most 100 iterations and stop when the log-likelihood gain is below 1e-6. Put a small floor on the variances (for example 1e-8) and guard against zero densities. After fitting, label the higher-variance state as stress and take the forward filtered probability at the last observation. Drop missing returns for each market separately. The 200-session average uses the back-adjusted prices directly; if back-adjusted levels could be non-positive, rebuild an index by cumulating returns. If a market has fewer than the required observations (60 for volatility, 200 for the gold trend, 500 for the HMM), give that market weight 0.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review regime-aware-balanced-wolf-2026 --match yes` (or `--match no --note "..."`)
