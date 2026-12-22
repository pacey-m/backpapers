# Large-Cap Momentum Long-Short (Australian size/BM/momentum interaction) (`momentum-largecap-ls-sp500-obrien-2010`)

- Outcome: **published** on 2026-12-22 (AI-generated, unverified)
- Paper: Interaction of size, book‐to‐market and momentum effects in Australia (Michael A. O’Brien, Tim Brailsford, Clive Gaunt, 2010). https://doi.org/10.1111/j.1467-629x.2009.00318.x
- Found by: openalex (`doi:10.1111/j.1467-629x.2009.00318.x`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. Only the abstract is available, and its momentum premium for large and mid-cap stocks can be tested on S&P 500 members using prices only. Size and book-to-market cannot be measured from prices, so they are left out.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Drop stocks with missing prices in the window. Use 21 sessions as one month. On a month-end where fewer than 50 stocks are eligible, return zero weights.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review momentum-largecap-ls-sp500-obrien-2010 --match yes` (or `--match no --note "..."`)
