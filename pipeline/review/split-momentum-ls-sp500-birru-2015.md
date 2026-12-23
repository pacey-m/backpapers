# 12-1 Momentum Long-Short on S&P 500 Stocks (disposition-effect test) (`split-momentum-ls-sp500-birru-2015`)

- Outcome: **published** on 2026-12-23 (AI-generated, unverified)
- Paper: Confusion of Confusions: A Test of the Disposition Effect and Momentum (Justin Birru, 2015). https://doi.org/10.1093/rfs/hhv007
- Found by: openalex (`doi:10.1093/rfs/hhv007`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract's tradable core is that momentum persists even where the disposition effect is absent, and the split-stock sample cannot be identified from adjusted closes. I test the underlying 12-1 momentum long-short on point-in-time S&P 500 members instead.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use positional lookbacks on the member price panel: price at t-21 divided by price at t-252, minus 1. Require valid prices at both points. Quintile size is floor(n/5) with a minimum of 1. If fewer than 50 stocks are valid, hold no position.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review split-momentum-ls-sp500-birru-2015 --match yes` (or `--match no --note "..."`)
