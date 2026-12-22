# Long-Run Factor Evidence: 12-1 Momentum Long-Short on S&P 500 Stocks (`momentum-12-1-ls-sp500-dimson-2017`)

- Outcome: **published** on 2026-12-22 (AI-generated, unverified)
- Paper: Factor-Based Investing: The Long-Term Evidence (Elroy Dimson, Paul Marsh, Mike Staunton, 2017). https://doi.org/10.3905/jpm.2017.43.5.015
- Found by: openalex (`doi:10.3905/jpm.2017.43.5.015`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract names stock-return momentum as one of the long-run factors tested, and a long-short 12-1 momentum rule can be built on point-in-time S&P 500 members. The details are my assumptions because only the abstract was available.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use trading-day offsets: 21 sessions for one month and 252 for twelve months. Drop NaN prices. Split ranks into thirds with floor(n/3) names per leg, or the nearest equivalent. Weights must sum to +1 long and -1 short.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review momentum-12-1-ls-sp500-dimson-2017 --match yes` (or `--match no --note "..."`)
