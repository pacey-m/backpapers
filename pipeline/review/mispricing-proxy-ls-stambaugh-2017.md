# Price-Only Mispricing Composite Long-Short (S&P 500) (`mispricing-proxy-ls-stambaugh-2017`)

- Outcome: **published** on 2026-12-22 (AI-generated, unverified)
- Paper: Mispricing Factors (Robert F. Stambaugh, Yu Yuan, 2017). https://doi.org/10.1093/rfs/hhw107
- Found by: openalex (`doi:10.1093/rfs/hhw107`); text used: abstract only (open-access PDF: HTTP 403 for https://academic.oup.com/rfs/article-pdf/30/4/1270/24433865/hhw107.pdf)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. Only the abstract is available. Most of the 11 anomalies need accounting data, but momentum and a price-based distress/idiosyncratic-volatility proxy can be built from S&P 500 closes, so a long-short composite-rank proxy is testable.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use daily simple returns. Require at least 252 sessions of history per stock; skip stocks with NaNs in the windows. Idiosyncratic volatility uses an OLS of stock return on the cross-sectional mean return (with intercept) over the last 126 sessions. If fewer than 50 stocks qualify, hold no change. Use ties-average ranking.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review mispricing-proxy-ls-stambaugh-2017 --match yes` (or `--match no --note "..."`)
