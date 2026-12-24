# Low-minus-High Climate Policy Uncertainty Beta Stocks (price proxy) (`cpu-beta-ls-sp500-treepongkaruna-2023`)

- Outcome: **published** on 2026-12-24 (AI-generated, unverified)
- Paper: Climate policy uncertainty and the cross-section of stock returns (Sirimon Treepongkaruna, Kam Fong Chan, Ihtisham Malik, 2023). https://doi.org/10.1016/j.frl.2023.103837
- Found by: openalex (`doi:10.1016/j.frl.2023.103837`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract describes a long-short sort of stocks on their exposure to climate policy uncertainty (CPU). The CPU index itself is not free price data, so I replace it with a price-based climate-policy proxy (clean energy minus fossil energy ETF returns) and test the same sort on S&P 500 stocks. This is a loose proxy, so confidence is low.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Drop stocks with missing returns in the 252-day window. Use simple returns. Compute the multivariate OLS via numpy lstsq, or vectorised across stocks. On the first decision, skip trading if fewer than 50 stocks have valid betas. The ETFs must have weight 0 always.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review cpu-beta-ls-sp500-treepongkaruna-2023 --match yes` (or `--match no --note "..."`)
