# Total Portfolio Macro Factor Risk Balancing (`factor-allocation-bass-2017`)

- Outcome: **published** on 2026-12-25 (AI-generated, unverified)
- Paper: Total Portfolio Factor, Not Just Asset, Allocation (Robert Bass, Scott Gladstone, Andrew Ang, 2017). https://doi.org/10.3905/jpm.2017.43.5.038
- Found by: openalex (`doi:10.3905/jpm.2017.43.5.038`); text used: abstract only (no open full text)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The abstract describes a factor-based allocation framework that stresses diversification across factors, which can be tested as a balanced-risk mix of macro factor portfolios built from liquid ETFs. It is an allocation scheme with no timing signal, and the details are our own assumptions because only the abstract is available.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use the last 253 closes with all seven ETFs present; if fewer are available, return all zeros (or no position). Factor volatilities and the covariance matrix use ddof=1. Net the ETF weights before computing portfolio volatility and gross exposure. Shorts in IEF, ACWI and SPY arise naturally from the spread legs and are intended.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review factor-allocation-bass-2017 --match yes` (or `--match no --note "..."`)
