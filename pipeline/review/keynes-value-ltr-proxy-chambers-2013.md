# Keynes-Style Value Proxy: Long-Term Loser Minus Winner in S&P 500 Stocks (`keynes-value-ltr-proxy-chambers-2013`)

- Outcome: **published** on 2026-12-21 (AI-generated, unverified)
- Paper: Retrospectives: John Maynard Keynes, Investment Innovator (David Chambers, Elroy Dimson, 2013). https://doi.org/10.1257/jep.27.3.213
- Found by: openalex (`doi:10.1257/jep.27.3.213`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract describes Keynes as a value investor with concentrated, contrarian, unconventional portfolios. Accounting data is not free, so I implemented a price-only value proxy: long-term reversal in S&P 500 stocks, long losers and short winners.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Skip stocks with NaN in the window. Decile size = max(10, floor(0.1*N)). Target weights are set at month-end and trade at the next close.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review keynes-value-ltr-proxy-chambers-2013 --match yes` (or `--match no --note "..."`)
