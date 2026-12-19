# Latin America Friday-Long / Monday-Short Weekday Spread (`latam-friday-monday-ls-kristjanpoller-2012`)

- Outcome: **published** on 2026-12-19 (AI-generated, unverified)
- Paper: DAY OF THE WEEK EFFECT IN LATIN AMERICAN STOCK MARKETS (Werner Kristjanpoller, 2012). https://doi.org/10.4067/s0718-88702012000100004
- Found by: openalex (`doi:10.4067/s0718-88702012000100004`); text used: open-access PDF (http://www.scielo.cl/pdf/rae/v27n1/art04.pdf), read in memory
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The paper's core finding is a weekday pattern (low Monday returns, high Friday returns) in Latin American equity indices. Latin American country ETFs can proxy those indices, so a Friday-long, Monday-short calendar rule can be tested with daily closes. The Colombia ETF GXG has no Yahoo data and is dropped.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use the weekday of the decision date. Wednesday decision: long 0.25 each. Thursday decision: short 0.25 each. All other decision days (Mon, Tue, Fri): zero weights. Gross exposure is 1.0 at most.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review latam-friday-monday-ls-kristjanpoller-2012 --match yes` (or `--match no --note "..."`)
