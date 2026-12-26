# Factor Momentum Allocation Across Equity Style Factors (Market-Hedged) (`tactical-factor-allocation-kim-2021`)

- Outcome: **failed** on 2026-12-26 (AI-generated, unverified)
- Paper: Tactical factor allocation for multifactor portfolios (Saejoon Kim, 2021). https://doi.org/10.1080/13504851.2021.1893893
- Found by: openalex (`doi:10.1080/13504851.2021.1893893`); text used: abstract only (no open full text)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The abstract describes a momentum-based tilt away from an equal-weighted mix of equity factors, which can be tested with long-history factor ETFs and SPY. The exact rule is not available, so standard factor-momentum choices fill the gaps.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Take month-end closes as the last available close in each calendar month and include the decision date as the current month-end. This needs 13 month-end observations. Gross exposure is 2.0 when invested, so make sure floating-point rounding of the 1/k weights cannot push the sum of absolute weights above 2 (for example, scale by 0.9999). SPY is traded, not only a signal.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review tactical-factor-allocation-kim-2021 --match yes` (or `--match no --note "..."`)
