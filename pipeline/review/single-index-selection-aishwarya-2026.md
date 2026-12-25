# Single Index Model Stock Selection with a Cash Exit (`single-index-selection-aishwarya-2026`)

- Outcome: **published** on 2026-12-25 (AI-generated, unverified)
- Paper: RISK-RETURN ANALYSIS FOR CONSTRUCTING AN OPTIMAL PORTFOLIO OF INDIAN FMCG STOCKS: AN APPLICATION OF SHARPE'S SINGLE INDEX MODEL (Aishwarya A M, Manoj Kumara N V., 2026). https://doi.org/10.5281/zenodo.25559881
- Found by: openalex (`doi:10.5281/zenodo.25559881`); text used: abstract only (no open full text)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. Sharpe's Single Index Model selection needs only past prices, a market proxy and a risk-free rate, so it can be run monthly as a rolling rule. The Indian FMCG stocks are replaced by S&P 500 members, which makes this a loose proxy.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Month-end closes are the last session of each calendar month in the history passed to the function; the decision date is the current month-end. Do not forward-fill a stock that lacks a current close; drop it. ^IRX is quoted in percent (for example 4.5 means 4.5% a year); use its last non-missing value, and floor nothing. Exclude SPY and ^IRX from the candidate stocks. Break ranking ties by ticker name so the result is deterministic. If fewer than 13 month-ends are available or SPY's variance is zero, hold cash. Stocks ranked at or above the last qualifying position are selected, and any with Z <= 0 get zero weight.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review single-index-selection-aishwarya-2026 --match yes` (or `--match no --note "..."`)
