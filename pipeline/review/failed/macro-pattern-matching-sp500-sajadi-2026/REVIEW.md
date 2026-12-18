# Macro Pattern-Matching Stock Selection (long-short S&P 500) (`macro-pattern-matching-sp500-sajadi-2026`)

- Outcome: **failed** on 2026-12-18 (AI-generated, unverified)
- Paper: Online Portfolio Selection Using Macroeconomic Pattern Matching (Seyed Mehrzad Asaad Sajadi, Sasan Barak, Ali Fereydooni, 2026). https://doi.org/10.1016/j.jedc.2026.105480
- Found by: openalex (`doi:10.1016/j.jedc.2026.105480`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. Only the abstract is available, but it describes a price-implementable pipeline: macro-asymmetry stock screen, correlation clustering, then macro-state analog matching. I rebuild it as a long-short S&P 500 strategy using Yahoo-traded macro proxies (TLT, USO, UUP, ^VIX).

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use log returns. If the regression is singular, use lstsq/pinv. ^VIX is a signal only (weight 0). Drop stocks with any NaN in the window. If the analog search has fewer than 40 valid days, use all valid ones. Stocks in the 500-session window of the macro series must align on dates (inner join).

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review macro-pattern-matching-sp500-sajadi-2026 --match yes` (or `--match no --note "..."`)
