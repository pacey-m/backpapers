# Bond Factor Forecasts for Long-Short Investment-Grade Credit (`credit-factor-timing-konstantinov-2026`)

- Outcome: **published** on 2026-12-26 (AI-generated, unverified)
- Paper: When Factors Sleep and Wake: The Dynamic Nature of Factor Investing in US and European Investment-Grade Credit (Gueorgui S. Konstantinov, Dominik Humer, 2026). https://doi.org/10.3905/jpm.2026.090
- Found by: openalex (`doi:10.3905/jpm.2026.090`); text used: abstract only (no open full text)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The four factors (level, steepness, spread, momentum) and the factor-based predictive regressions can all be built from daily prices of US Treasury and investment-grade corporate bond ETFs. Only the abstract is available, so this is a loose proxy with documented assumptions.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Return weights for all eight tickers, with 0 for SHY, IEF and TLT. The history may begin mid-month: the first month-end close in the window is still a valid month-end, because it is the last session of that month. If the window is cut so that the first month holds only its last few sessions, that is also fine. Use numpy.linalg.lstsq for the regression. Drop months where any of the eight tickers lacks a price. Break ranking ties by the order of the instrument list. If any volatility is zero or NaN, hold nothing.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review credit-factor-timing-konstantinov-2026 --match yes` (or `--match no --note "..."`)
