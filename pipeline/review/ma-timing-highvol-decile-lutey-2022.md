# Moving-Average Timing of High-Volatility S&P 500 Stocks (`ma-timing-highvol-decile-lutey-2022`)

- Outcome: **published** on 2026-12-23 (AI-generated, unverified)
- Paper: Robust Testing for Bollinger Band, Moving Average and Relative Strength Index (Matt Lutey, 2022). https://doi.org/10.58886/jfi.v20i1.3218
- Found by: openalex (`doi:10.58886/jfi.v20i1.3218`); text used: abstract only (open-access PDF: GET https://jfi.aof-mbaa.org/index.php/jfi/article/download/3218/3088 failed: <urlopen error [Errno -2] Name or service not known>)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract describes moving-average timing of volatility-sorted stock portfolios, which can be approximated with S&P 500 members' daily prices. Details are filled in with standard choices and listed as deviations.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use only members with full 252-session history. Treat NaN closes as ineligible. The 200-day SMA includes the decision-day close. If fewer than 20 eligible stocks, hold cash.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review ma-timing-highvol-decile-lutey-2022 --match yes` (or `--match no --note "..."`)
