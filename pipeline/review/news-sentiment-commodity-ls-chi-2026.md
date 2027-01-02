# News Sentiment Long-Short in Commodity Futures (`news-sentiment-commodity-ls-chi-2026`)

- Outcome: **not_replicable** on 2027-01-02 (AI-generated, unverified)
- Paper: News Sentiment and Commodity Futures Investing (Yeguang Chi, Lina El-Jahel, Thanh Vu, 2026). https://doi.org/10.2139/ssrn.7827262
- Found by: ssrn (`doi:10.2139/ssrn.7827262`); text used: full text (https://openrepository.aut.ac.nz/server/api/core/bitstreams/90d2efd6-4b85-4c20-bdfe-4eca92cc321c/content), read in memory, references and proofs removed (4,526 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: not_replicable. The paper's main strategy sorts commodity futures each week on news sentiment from the licensed Refinitiv MarketPsych Indices. That text-based signal cannot be computed from our price data, and another signal in its place would be a different strategy.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: 0.45, annual return: 0.0828, annual vol: None
- Where: Table 3, News sentiment row, last column (weekly Q4-Q1 long-short after transaction costs). Before costs the same table gives a Sharpe ratio of 0.557 and an annual return of 10.246%.

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review news-sentiment-commodity-ls-chi-2026 --match yes` (or `--match no --note "..."`)
