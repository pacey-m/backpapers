# Liquidity Beta Long-Short Spread in S&P 500 Stocks (`liquidity-beta-spread-sp500-dong-2017`)

- Outcome: **published** on 2026-12-23 (AI-generated, unverified)
- Paper: Liquidity Risk and Mutual Fund Performance (Xi Dong, Shu Hai Feng, Ronnie Sadka, 2017). https://doi.org/10.1287/mnsc.2017.2851
- Found by: openalex (`doi:10.1287/mnsc.2017.2851`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The paper studies mutual funds, but its core cross-sectional idea (a long-short spread on liquidity beta) can be approximated with price-only liquidity-beta sorts on S&P 500 stocks. Only the abstract was available, so the implementation is a loose proxy.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use pandas returns. Drop stocks with NaNs in the window. Estimate the regression with numpy least squares (intercept, market return, proxy return). Quintile = floor(n/5) stocks per leg (at least 1). Weights: +1/k for each long, -1/k for each short. HYG and IEF always get weight 0.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review liquidity-beta-spread-sp500-dong-2017 --match yes` (or `--match no --note "..."`)
