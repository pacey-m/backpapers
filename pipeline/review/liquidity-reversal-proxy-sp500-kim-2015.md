# Weekly Liquidity-Provision Reversal Proxy (S&P 500 Long-Short) (`liquidity-reversal-proxy-sp500-kim-2015`)

- Outcome: **published** on 2026-12-24 (AI-generated, unverified)
- Paper: Individual Investor Sentiment and Stock Returns: Evidence from the Korean Stock Market (Minhyuk Kim, Jin-Woo Park, 2015). https://doi.org/10.1080/1540496x.2015.1062305
- Found by: openalex (`doi:10.1080/1540496x.2015.1062305`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. Only the abstract is available, and it describes contrarian individual investors who earn a short-horizon return for providing liquidity. The investor-flow data are not available, so I test the closest price-only proxy: a weekly short-term reversal long-short on S&P 500 stocks.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Skip stocks with missing prices in the 5-session window. Use at least 10 names per leg. If the universe is too small, hold no position.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review liquidity-reversal-proxy-sp500-kim-2015 --match yes` (or `--match no --note "..."`)
