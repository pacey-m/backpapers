# Mean-Variance Mix of Local Size, Value and Momentum Factor Funds (`factor-funds-eun-2010`)

- Outcome: **published** on 2026-12-26 (AI-generated, unverified)
- Paper: International Diversification with Factor Funds (Cheol S. Eun, Sandy Lai, Frans A. de Roon, Zhe Zhang, 2010). https://doi.org/10.1287/mnsc.1100.1191
- Found by: openalex (`doi:10.1287/mnsc.1100.1191`); text used: abstract only (no open full text)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. Size, value and momentum factor funds can be approximated by long-short pairs of liquid US and developed ex-US ETFs, and the mean-variance weights need only past prices. With only the abstract available and regional ETF proxies for the local factors, the test is loose.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Month-end price = last available close in each calendar month; the decision date is the current month-end. Require all ten ETFs to have 31 month-end closes, otherwise hold nothing. Solve the tangency problem with numpy only: minimise 0.5*y'Sy - mu'y subject to y >= 0 (for example cyclic coordinate descent from zero, with a fixed tolerance and iteration limit, adding 1e-10 to the diagonal of S), then set w = y / sum(y). If y is all zero, return zero weights. An active-set enumeration over the 63 subsets is an equally valid deterministic alternative. If floating-point error makes gross exposure exceed 2, rescale to 2.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review factor-funds-eun-2010 --match yes` (or `--match no --note "..."`)
