# Polynomial-Kernel Classifier Timing on the S&P 500 (`svm-poly-spy-timing-ozimek-2026`)

- Outcome: **published** on 2026-12-24 (AI-generated, unverified)
- Paper: Regime-conditional Distributional Comparison of Trading Strategies: A GAMLSS/ZAGA Framework Applied to the S&P 500 (Krzysztof Ozimek, 2026). https://doi.org/10.2139/ssrn.7058418
- Found by: ssrn (`doi:10.2139/ssrn.7058418`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. Only the abstract is available. It describes a polynomial-kernel SVM trading strategy on the S&P 500 versus buy-and-hold, which can be approximated with a deterministic polynomial-kernel classifier on SPY's lagged returns. The GAMLSS/ZAGA comparison framework itself is not a trading rule.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use only the history window supplied (about 700 sessions). Training needs 500 samples plus 5 lags plus 1 label day. Standardise features with the training-window standard deviation, with no mean subtraction. If the matrix solve fails, hold the previous position. Weight is 1 or 0 only.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review svm-poly-spy-timing-ozimek-2026 --match yes` (or `--match no --note "..."`)
