# Single Index Model Cut-off Portfolio on S&P 500 Stocks (`single-index-optimal-nischitha-2026`)

- Outcome: **published** on 2026-12-25 (AI-generated, unverified)
- Paper: RISK-RETURN ANALYSIS FOR CONSTRUCTING AN OPTIMAL PORTFOLIO OF INDIAN ENERGY, PHARMACEUTICAL AND UTILITY STOCKS: AN APPLICATION OF SHARPE'S SINGLE INDEX MODEL (Nischitha S, Manoj Kumara N V., 2026). https://doi.org/10.5281/zenodo.25564389
- Found by: openalex (`doi:10.5281/zenodo.25564389`); text used: abstract only (no open full text)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The core rule, Sharpe's Single Index Model ranking by excess return-to-beta with a cut-off rate, needs only price returns, a market proxy and a T-bill rate. The five Indian stocks and the Nifty 50 are replaced by point-in-time S&P 500 members and SPY, so this is a loose test of the method.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
- Build month-end closes by taking the last session of each calendar month from the history. The decision date is itself a month-end.
- Do not forward-fill a stock's missing month-end closes across months. Drop any stock with a missing value among the 13.
- SPY may also appear among the columns alongside the members. It and ^IRX must be excluded from the candidates.
- If ^IRX is missing on the date, use its last non-missing value. Negative values may be used as they are.
- Break ranking ties by ticker name so the result is deterministic.
- 'Last ranked stock with ratio > C_i' means the largest such index in the sorted list.
- If the market variance is zero or no stock passes the filters, return all-zero weights.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review single-index-optimal-nischitha-2026 --match yes` (or `--match no --note "..."`)
