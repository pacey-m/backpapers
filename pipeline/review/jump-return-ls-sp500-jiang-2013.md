# Cross-Sectional Jump Return Long-Short in S&P 500 Stocks (`jump-return-ls-sp500-jiang-2013`)

- Outcome: **published** on 2026-12-22 (AI-generated, unverified)
- Paper: Stock Price Jumps and Cross-Sectional Return Predictability (George J. Jiang, Tong Yao, 2013). https://doi.org/10.1017/s0022109013000513
- Found by: openalex (`doi:10.1017/s0022109013000513`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. Only the abstract is available, but it describes jump-based cross-sectional return sorting, which can be built from daily S&P 500 closes. The signal is a jump-return sort on point-in-time S&P 500 members, with every unstated detail filled in as an assumption.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use a 250-session window plus 60 sessions of prior scale, which fits within the ~500-session SP500 history. Handle NaNs by dropping the stock. Scale s_t must be > 0. Compute the weights at the month-end close.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review jump-return-ls-sp500-jiang-2013 --match yes` (or `--match no --note "..."`)
