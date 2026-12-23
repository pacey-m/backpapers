# Cross-sectional Momentum Long-Short (JSE style effects, S&P 500 test) (`momentum-ls-sp500-muller-2013`)

- Outcome: **published** on 2026-12-23 (AI-generated, unverified)
- Paper: Style-based effects on the Johannesburg Stock Exchange: A graphical time-series approach (C Muller, Mike Ward, 2013). https://doi.org/10.1080/10293523.2013.11082552
- Found by: openalex (`doi:10.1080/10293523.2013.11082552`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. Of the styles the abstract lists, only momentum can be built from daily prices. It is implemented as a long-short cross-sectional momentum rule on point-in-time S&P 500 members. The other styles (earnings yield, dividend yield, price to book, and so on) need accounting data.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use only stocks with full 252-session history on the decision date. Drop NaN prices. Quintile size is floor(N*0.2), at least 1. The first decision is the first month-end with enough history.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review momentum-ls-sp500-muller-2013 --match yes` (or `--match no --note "..."`)
