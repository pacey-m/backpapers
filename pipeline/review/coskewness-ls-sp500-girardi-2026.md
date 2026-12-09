# Downside Risk (Coskewness) Long-Short in S&P 500 Stocks (`coskewness-ls-sp500-girardi-2026`)

- Outcome: **published** on 2026-12-09 (AI-generated, unverified)
- Paper: Downside Risk Premia (Fabio Girardi, Paul Georg Schneider, 2026). https://doi.org/10.2139/ssrn.7753958
- Found by: ssrn (`doi:10.2139/ssrn.7753958`); text used: abstract only (no open full text)
- Model: claude-opus-5-5
- Decision: replicate. The paper is mainly an asset-pricing model, but its central priced effect is the coskewness (downside-risk) premium in equities. A long-short sort on coskewness can be computed from daily S&P 500 stock prices and SPY, so it is tested here from the abstract only, with low confidence.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use the last 253 closes up to and including the decision date. Drop any stock with a NaN in that window or with zero residual variance. If fewer than 25 stocks are eligible, return all zeros. Quintile size is floor(N/5), with at least 1 stock per leg. Break ties in the ranking by ticker so results are deterministic. The SPY weight must be exactly 0.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review coskewness-ls-sp500-girardi-2026 --match yes` (or `--match no --note "..."`)
