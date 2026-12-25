# CAPM Beta: Long High-Beta, Short Low-Beta Stocks (`capm-beta-fama-1973`)

- Outcome: **published** on 2026-12-25 (AI-generated, unverified)
- Paper: Risk, Return, and Equilibrium: Empirical Tests (Eugene F. Fama, James D. MacBeth, 1973). https://doi.org/10.1086/260061
- Found by: openalex (`doi:10.1086/260061`); text used: abstract only (no open full text)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The signal is each stock's CAPM beta, which needs only price returns, so it can be tested as a high-minus-low beta sort on the point-in-time S&P 500. Only the abstract is available, so the details follow widely documented conventions.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Build month-end closes by taking the last row of each calendar month in the history; the decision date is itself a month-end. Do not forward-fill across missing months: a monthly return is missing if either month-end close is missing. The market average uses the columns supplied on the decision date (current members). The first decisions in early 2018 have about 23 to 24 monthly returns because prices start in 2016. Break ties in beta by ticker name so the result is deterministic. Skip stocks with a NaN price on the decision date.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review capm-beta-fama-1973 --match yes` (or `--match no --note "..."`)
