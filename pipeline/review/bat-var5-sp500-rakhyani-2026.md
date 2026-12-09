# Betting Against Left-Tail Risk (5% VaR) in S&P 500 Stocks (`bat-var5-sp500-rakhyani-2026`)

- Outcome: **published** on 2026-12-09 (AI-generated, unverified)
- Paper: How Do Beta and Other Risk‐Based Portfolio Strategies Perform in Major Asian Markets? (Sarika Rakhyani, Sanjay Sehgal, 2026). https://doi.org/10.1002/ijfe.70329
- Found by: openalex (`doi:10.1002/ijfe.70329#betting-against-left-tail-risk`); text used: abstract only (open-access PDF: HTTP 403 for https://onlinelibrary.wiley.com/doi/pdfdirect/10.1002/ijfe.70329)
- One of several strategies in this paper: Betting against left-tail risk: Each month, rank S&P 500 members by the 5% historical value-at-risk of their daily returns over the past year. Go long the stocks with the least left-tail risk and short those with the most (quintiles, equal-weighted), rebalanced monthly. The paper ties this anomaly to institutional holdings rather than retail trading.
- Model: claude-opus-5-5
- Decision: replicate. Historical value-at-risk can be computed from daily closes of S&P 500 members, so a long-short quintile sort on left-tail risk is directly implementable. It ranks stocks on the size of their worst daily returns, which is a different signal from the beta, idiosyncratic-volatility and lottery entries from the same paper. Only the abstract is available, so the details are our assumptions.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use pct_change on the 253 most recent closes to get up to 252 daily returns, and drop NaNs per stock. Take np.percentile(r, 5) and negate it. Quintile size n = floor(N/5) with at least 1 stock. The long leg is the n stocks with the smallest left-tail risk and the short leg the n stocks with the largest. Break ties by ticker for determinism. If fewer than 10 stocks are eligible (for example in the first months, when history is short), return all-zero weights.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review bat-var5-sp500-rakhyani-2026 --match yes` (or `--match no --note "..."`)
