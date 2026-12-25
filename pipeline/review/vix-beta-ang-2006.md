# Aggregate Volatility Beta: Long Low, Short High VIX Sensitivity (`vix-beta-ang-2006`)

- Outcome: **published** on 2026-12-25 (AI-generated, unverified)
- Paper: The Cross-Section of Volatility and Expected Returns (Andrew Ang, Robert J. Hodrick, Yuhang Xing, Xiaoyan Zhang, 2006). https://doi.org/10.3386/w10852
- Found by: openalex (`doi:10.3386/w10852#aggregate-volatility-beta-vix-sensitivity`); text used: abstract only (open-access PDF: HTTP 403 for https://doi.org/10.3386/w10852)
- One of several strategies in this paper: Aggregate volatility beta (VIX sensitivity): Monthly, for each S&P 500 stock, regress the past month's daily returns on SPY returns and daily changes in ^VIX. Go long the quintile with the lowest VIX beta and short the quintile with the highest.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The VIX sensitivity of each stock needs only daily closes of S&P 500 members, SPY and ^VIX, so the long-short quintile sort can be tested directly. It sorts on co-movement with VIX changes, which is a different signal from a sort on volatility levels.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
SPY and ^VIX columns must be excluded from the ranking; take the stock columns as the day's S&P 500 members only (SPY and ^VIX are not members). Compute returns without forward-filling missing prices (pct_change with fill_method=None). Include the last session of the previous month in the price slice so the first return of the month exists. Break ties in b_vix by ticker name so results are deterministic. Skip stocks whose regression design matrix is rank-deficient. If n is 0 or the window has fewer than 17 valid SPY/VIX sessions, return all-zero weights. Keep the sum of absolute weights at or below 2 despite floating-point rounding, for example by multiplying by (1 - 1e-9).

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review vix-beta-ang-2006 --match yes` (or `--match no --note "..."`)
