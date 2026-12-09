# Betting Against Idiosyncratic Volatility (S&P 500, monthly quintiles) (`bai-ivol-sp500-rakhyani-2026`)

- Outcome: **published** on 2026-12-09 (AI-generated, unverified)
- Paper: How Do Beta and Other Risk‐Based Portfolio Strategies Perform in Major Asian Markets? (Sarika Rakhyani, Sanjay Sehgal, 2026). https://doi.org/10.1002/ijfe.70329
- Found by: openalex (`doi:10.1002/ijfe.70329#betting-against-idiosyncratic-volatility`); text used: abstract only (open-access PDF: HTTP 403 for https://onlinelibrary.wiley.com/doi/pdfdirect/10.1002/ijfe.70329)
- One of several strategies in this paper: Betting against idiosyncratic volatility: Each month, compute each S&P 500 member's residual volatility from a regression of the past month's daily returns on SPY. Go long the lowest-IVOL quintile and short the highest-IVOL quintile, equal-weighted, rebalanced monthly. The paper finds this the best strategy in Korea.
- Model: claude-opus-5-5
- Decision: replicate. The betting-against-idiosyncratic-volatility rule needs only daily stock and market prices, so it can be tested on point-in-time S&P 500 members with SPY as the market factor. Its signal (residual volatility) differs from the main BAB entry (beta) and from the lottery entry (MAX), and it is built from the abstract only.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use the last 22 rows of the price window (decision date inclusive) and compute pct_change, giving 21 returns. Skip any stock with NaN in those rows. Vectorise the regression: beta = cov(r_i, r_m)/var(r_m), alpha = mean(r_i) - beta*mean(r_m), residuals = r_i - alpha - beta*r_m, IVOL = sqrt(sum(resid^2)/(n-2)). Break ties in the IVOL ranking deterministically, for example by sorting on (IVOL, ticker). n_q = max(1, floor(N/5)). If fewer than 10 stocks are valid, or SPY data is missing, return all-zero weights. Always give SPY weight 0. On the first decision date, proceed as usual if 22 closes are available.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review bai-ivol-sp500-rakhyani-2026 --match yes` (or `--match no --note "..."`)
