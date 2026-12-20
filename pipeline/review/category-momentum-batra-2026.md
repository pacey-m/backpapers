# Large-Cap Momentum Winners Minus Losers (S&P 500) (`category-momentum-batra-2026`)

- Outcome: **published** on 2026-12-19 (AI-generated, unverified)
- Paper: How Do Different Stock Strategies Perform Compared to the Overall Stock Market? (Anish Batra, 2026). https://doi.org/10.2139/ssrn.7677539
- Found by: ssrn (`doi:10.2139/ssrn.7677539`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. Only the momentum arm of the paper (stocks picked on prior price performance) can be built from daily prices. I implemented it from the abstract as a long-short 12-1 momentum rule on point-in-time S&P 500 members. The growth, value and undervalued arms need P/E and other fundamentals.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Skip stocks with fewer than 253 sessions of history or with NaN prices at either end of the lookback. If fewer than 50 stocks are eligible, hold no positions. Each tail has floor(0.1*N) stocks, with a minimum of 1.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review category-momentum-batra-2026 --match yes` (or `--match no --note "..."`)
