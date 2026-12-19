# Cross-Sectional 14-Day RSI Reversal, Long-Short on S&P 500 Stocks (`rsi-decile-reversal-ls-sp500-dichtl-2019`)

- Outcome: **published** on 2026-12-19 (AI-generated, unverified)
- Paper: Investing in the S&P 500 index: Can anything beat the buy‐and‐hold strategy? (Hubert Dichtl, 2019). https://doi.org/10.1002/rfe.1078
- Found by: openalex (`doi:10.1002/rfe.1078#rsi-overreaction-reversal-on-s-p-500-stocks`); text used: abstract only (no open full text)
- One of several strategies in this paper: RSI overreaction reversal on S&P 500 stocks: Contrarian rule on SP500 members: long the lowest and short the highest 14-day RSI decile, weekly rebalance.
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract names RSI overreaction/underreaction rules as the best performers; the assigned variant, a cross-sectional contrarian 14-day RSI decile long-short on S&P 500 members with weekly rebalancing, can be built from daily closes. It differs from the main entry (a single-index timing rule on the index) in signal use and instruments.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Drop stocks with missing recent prices. Decile size is floor(0.1*N), minimum 10 stocks per side (or return flat if fewer than 100 valid stocks). Compute RSI vectorized over columns using only the last ~60 closes. Weekly turnover is high, so costs matter.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review rsi-decile-reversal-ls-sp500-dichtl-2019 --match yes` (or `--match no --note "..."`)
