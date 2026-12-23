# Covered-Call ETF Short-Volatility Leg, Beta-Hedged (`covered-call-shortvol-hedged-israelov-2018`)

- Outcome: **published** on 2026-12-23 (AI-generated, unverified)
- Paper: Covering the world: global evidence on covered calls (Roni Israelov, Matthew Klein, Harsha Tummala, 2018). https://doi.org/10.21314/jor.2018.394
- Found by: openalex (`doi:10.21314/jor.2018.394`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. Only the abstract is available and the exact covered-call attribution needs option prices. The short-volatility component can still be isolated and tested with a covered-call ETF (XYLD) hedged against its equity beta, which is a loose price-only proxy.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use daily simple returns. Beta is computed up to and including the decision date. With fewer than 252 XYLD observations, return zero weights.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review covered-call-shortvol-hedged-israelov-2018 --match yes` (or `--match no --note "..."`)
