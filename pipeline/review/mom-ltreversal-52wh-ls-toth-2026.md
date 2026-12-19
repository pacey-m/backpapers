# Momentum plus Long-Term Reversal with 52-Week-High Filter (Long-Short, S&P 500) (`mom-ltreversal-52wh-ls-toth-2026`)

- Outcome: **published** on 2026-12-19 (AI-generated, unverified)
- Paper: Choosing an investment strategy for retirement portfolios under regulatory constraints: evidence from the Eurozone (Péter Tóth, Jana Zausinová, 2026). https://doi.org/10.9770/j8353583372
- Found by: openalex (`doi:10.9770/j8353583372`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract describes a price-only rule (12-month momentum plus long-term reversal, 52-week-high filter, inverse-volatility weights, monthly rebalancing) that can be tested on S&P 500 members. The Eurozone stocks and the 5-year window are not available, so I use proxies and make the test long-short.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Trades execute at the next close. Use only stocks with non-NaN prices over the full 480-session window. Use iloc positions: t = last row, t-21 = iloc[-22], t-252 = iloc[-253], t-480 = iloc[-481]. Percentile ranks via pandas rank(pct=True). The short leg ignores the 52-week-high filter.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review mom-ltreversal-52wh-ls-toth-2026 --match yes` (or `--match no --note "..."`)
