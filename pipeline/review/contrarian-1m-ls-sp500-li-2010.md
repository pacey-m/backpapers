# Short-Horizon Contrarian Long-Short on S&P 500 Stocks (China-Inspired) (`contrarian-1m-ls-sp500-li-2010`)

- Outcome: **published** on 2026-12-20 (AI-generated, unverified)
- Paper: Momentum and seasonality in Chinese stock markets (Bin Li, Judy Qiu, Yanhui Wu, 2010). https://research-repository.uwa.edu.au/en/publications/3a26e17a-6bbf-4b9d-a99a-02a6ed228a5c
- Found by: openalex (`title:momentum and seasonality in chinese stock markets`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract describes a short-horizon contrarian strategy (1-3 month formation and holding) that can be implemented with monthly closing prices. It is tested here on S&P 500 members as a long-short reversal, since Chinese A-shares are not available.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: 0.12, annual vol: None
- Where: Abstract: contrarian strategies yield about 12% per annum on average (Chinese stocks, 1994-2007).

## Notes from extraction to coding
Use month-end decision dates. The formation window is 21 sessions. Skip stocks with NaN in the window. Deciles are floor(n/10) stocks, at least 1. Weights sum to zero net.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review contrarian-1m-ls-sp500-li-2010 --match yes` (or `--match no --note "..."`)
