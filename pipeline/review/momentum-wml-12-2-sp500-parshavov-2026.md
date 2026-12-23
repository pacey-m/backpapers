# 12-2 Winners-Minus-Losers Momentum on S&P 500 Stocks (`momentum-wml-12-2-sp500-parshavov-2026`)

- Outcome: **published** on 2026-12-23 (AI-generated, unverified)
- Paper: Methods of Quantitative Anomaly Analysis and Portfolio Optimization Based on Fama–French Regression (Nikita Andreevich Parshavov, Natalia Vladimirovna Gryzunova, Aziza Muhamadiyaevna Tramova, И. А. Киселева, 2026). https://doi.org/10.21203/rs.3.rs-12087890/v1
- Found by: openalex (`doi:10.21203/rs.3.rs-12087890/v1`); text used: open-access PDF (https://www.researchsquare.com/article/rs-12087890/v1.pdf?c=1797856179000), read in memory
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. Most of the paper is factor regressions and fundamental long-short spreads that need accounting data, but its momentum leg (12-2 winners minus losers) can be traded with daily prices on S&P 500 members. The calendar-effect and fundamental parts cannot be turned into a distinct, testable strategy beyond what is already in the library.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Only rank stocks with at least 253 sessions of history available. Expect the book to be rebuilt every month-end. The quintile size is round(0.2*N) with a minimum of 1.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review momentum-wml-12-2-sp500-parshavov-2026 --match yes` (or `--match no --note "..."`)
