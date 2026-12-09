# Betting Against Beta (S&P 500 proxy of an Asian-markets study) (`bab-asia-sp500-rakhyani-2026`)

- Outcome: **published** on 2026-12-09 (AI-generated, unverified)
- Paper: How Do Beta and Other Risk‐Based Portfolio Strategies Perform in Major Asian Markets? (Sarika Rakhyani, Sanjay Sehgal, 2026). https://doi.org/10.1002/ijfe.70329
- Found by: openalex (`doi:10.1002/ijfe.70329`); text used: abstract only (open-access PDF: HTTP 403 for https://onlinelibrary.wiley.com/doi/pdfdirect/10.1002/ijfe.70329)
- Model: claude-opus-5-5
- Decision: replicate. Betting against beta needs only daily stock and market prices, so it can be tested on the point-in-time S&P 500 universe as a loose proxy for the paper's Asian stock markets. Only the abstract is available, so every detail below is an assumption.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use pairwise-available returns when computing covariance (drop days where either the stock or SPY is NaN). Skip stocks whose SPY-return variance window is degenerate. If fewer than 20 stocks are eligible, return all-zero weights. Ties in rank use the average rank. Beta_L and beta_H are weighted averages of the shrunk betas, which are always positive in practice. If either leg beta is <= 0.1, floor it at 0.1. Weights for stocks no longer in the index at the next rebalance are simply dropped (set to 0).

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review bab-asia-sp500-rakhyani-2026 --match yes` (or `--match no --note "..."`)
