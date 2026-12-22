# 10-Day Moving-Average Timing on High-Volatility Stocks (UK paper, tested on S&P 500) (`ma10-timing-highvol-quintile-ahmad-2017`)

- Outcome: **published** on 2026-12-22 (AI-generated, unverified)
- Paper: Assesing Performance of Moving Average Investment Timing Strategy Over the UK Stock Market (Muhammad Ishfaq Ahmad, Wang Guohui, Muhammad Yasir Rafiq, Mudassar Hasan, Ata-Ul-Haq Chohan, Anika Sattar, 2017). https://doi.org/10.1353/jda.2017.0077
- Found by: openalex (`doi:10.1353/jda.2017.0077`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract describes a daily 10-day moving-average timing rule applied to volatility-sorted stock quintiles, following Han, Yang and Zhou (2013). This can be tested on point-in-time S&P 500 members with daily closes.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use only the members present on the decision date and require at least 60 sessions of valid prices. A stock whose MA or volatility cannot be computed gets weight 0. N is the count of eligible stocks in the quintile, with a minimum of 1.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review ma10-timing-highvol-quintile-ahmad-2017 --match yes` (or `--match no --note "..."`)
