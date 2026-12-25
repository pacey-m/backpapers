# Single Index Model Stock Selection (Excess Return to Beta) (`single-index-selection-neethu-2026`)

- Outcome: **published** on 2026-12-25 (AI-generated, unverified)
- Paper: RISK-RETURN ANALYSIS FOR CONSTRUCTING AN OPTIMAL PORTFOLIO OF INDIAN IT AND TELECOMMUNICATION STOCKS: AN APPLICATION OF SHARPE'S SINGLE INDEX MODEL (Neethu M, Manoj Kumara N V., 2026). https://doi.org/10.5281/zenodo.25557982
- Found by: openalex (`doi:10.5281/zenodo.25557982`); text used: abstract only (no open full text)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The abstract describes Sharpe's single index model selection rule (rank by excess return over beta, apply a cut-off, hold the risk-free asset if nothing qualifies), which needs only past prices. The NSE stocks are mostly unavailable, so it is tested on S&P 500 members.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Month-end closes are the last available close in each calendar month up to the decision date. Do not forward-fill missing stock data across months; drop any stock with a NaN among its 13 month-end closes. Exclude BIL and SPY from the stock candidates. If BIL or SPY lacks 13 month-ends, or SPY's variance is zero, return all-zero weights. Break ranking ties by ticker name so results are deterministic.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review single-index-selection-neethu-2026 --match yes` (or `--match no --note "..."`)
