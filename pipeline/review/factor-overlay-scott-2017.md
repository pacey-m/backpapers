# Equal-Weighted Factor Premia Overlay (Market-Hedged) (`factor-overlay-scott-2017`)

- Outcome: **published** on 2026-12-26 (AI-generated, unverified)
- Paper: A Wealth Management Perspective on Factor Premia and the Value of Downside Protection (Louis O. Scott, Stefano M. F. G. Cavaglia, 2017). https://doi.org/10.3905/jpm.2017.43.3.033
- Found by: openalex (`doi:10.3905/jpm.2017.43.3.033`); text used: abstract only (no open full text)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The abstract describes an equal-weighted, constant allocation to conventional factor premia laid over global equities, and those premia can be approximated with long factor ETFs hedged by short market ETFs. We test the market-neutral premia overlay, because its returns differ from simply holding equities.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Weights are constant: +0.10 for each of the ten long ETFs, -0.50 for SPY and -0.50 for EFA. The sum of absolute weights is exactly the limit of 2, so make sure floating-point rounding does not push it above 2. No lookback is needed, so the first decision can be the first month-end available.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review factor-overlay-scott-2017 --match yes` (or `--match no --note "..."`)
