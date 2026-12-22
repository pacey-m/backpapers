# Persistent Momentum Without Reversal, S&P 500 Long-Short (`momentum-noreversal-sp500-conrad-2016`)

- Outcome: **published** on 2026-12-22 (AI-generated, unverified)
- Paper: Momentum and Reversal: Does What Goes Up Always Come Down? (Jennifer S. Conrad, M. Deniz Yavuz, 2016). https://doi.org/10.1093/rof/rfw006
- Found by: openalex (`doi:10.1093/rof/rfw006`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. Only the abstract is available. Its testable core is that intermediate-horizon winners keep their momentum without reversing, so I implement a 12-1 momentum long-short on point-in-time S&P 500 members. The size and book-to-market sort cannot be done from prices.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use position t-21 and t-252 counted from the last row of the history (the decision date). Skip stocks with NaN at either point. Use floor(n/10), at least 1, stocks per leg. Return zero weights if fewer than 50 valid stocks.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review momentum-noreversal-sp500-conrad-2016 --match yes` (or `--match no --note "..."`)
