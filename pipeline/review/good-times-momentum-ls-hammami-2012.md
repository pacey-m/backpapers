# Momentum Long-Short Active Only in Good Economic Times (`good-times-momentum-ls-hammami-2012`)

- Outcome: **published** on 2026-12-22 (AI-generated, unverified)
- Paper: Momentum investing across economic states: evidence of market inefficiency in good times (Yacine Hammami, 2012). https://doi.org/10.1080/09603107.2012.705426
- Found by: openalex (`doi:10.1080/09603107.2012.705426`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract describes a standard winners-minus-losers momentum strategy, conditioned on economic state (good times, when the expected market risk premium is low). Implementable on S&P 500 members with prices only, using a price-based good-times proxy.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use roughly 21 sessions per month and 252 for 12 months. SPY month-end closes come from the last session of each calendar month in the history window. If fewer than 12 month-ends of SPY history are available, hold cash. Decile size = floor(n/10), at least 1. Return all-zero weights in bad times, SPY weight always 0.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review good-times-momentum-ls-hammami-2012 --match yes` (or `--match no --note "..."`)
