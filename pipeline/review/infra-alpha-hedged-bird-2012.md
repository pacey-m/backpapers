# Infrastructure Excess Return, Market-Hedged (`infra-alpha-hedged-bird-2012`)

- Outcome: **published** on 2026-12-19 (AI-generated, unverified)
- Paper: Infrastructure: Real Assets and Real Returns (Ron Bird, Harry Liem, Susan Thorp, 2012). https://doi.org/10.1111/j.1468-036x.2012.00650.x
- Found by: openalex (`doi:10.1111/j.1468-036x.2012.00650.x`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. Only the abstract is available. It reports excess returns for infrastructure after controlling for market factors, so I test that as a beta-hedged long infrastructure ETF vs. short S&P 500 spread. The option-based replication cannot be tested with daily price data.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Weights are applied at the next session's close, per the engine. If gross exposure exceeds 2, scale both weights by 2/gross. Use simple daily returns from adjusted closes.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review infra-alpha-hedged-bird-2012 --match yes` (or `--match no --note "..."`)
