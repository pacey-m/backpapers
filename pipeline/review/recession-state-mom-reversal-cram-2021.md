# Business-Cycle-Conditioned Momentum and Reversal (price-proxy states) (`recession-state-mom-reversal-cram-2021`)

- Outcome: **published** on 2026-12-23 (AI-generated, unverified)
- Paper: Late to Recessions: Stocks and the Business Cycle (Roberto Gómez Cram, 2021). https://doi.org/10.1111/jofi.13100
- Found by: openalex (`doi:10.1111/jofi.13100`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract describes a state-dependent rule: momentum in recessions, reversal in expansions. The paper's macro state-space recession dating is unavailable, so I replace it with an SPY-price-based recession proxy and trade a long-short S&P 500 stock strategy.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
If fewer than 252 sessions of SPY history exist, hold cash. Stocks need 253 sessions of history in momentum mode and 22 in reversal mode. Never give SPY a non-zero weight. Use the same quintile size for both legs (at least 5 stocks per leg, else hold cash).

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review recession-state-mom-reversal-cram-2021 --match yes` (or `--match no --note "..."`)
