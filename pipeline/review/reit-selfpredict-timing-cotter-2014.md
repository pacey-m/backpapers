# Residential REIT Self-Predictability Timing (`reit-selfpredict-timing-cotter-2014`)

- Outcome: **published** on 2026-12-20 (AI-generated, unverified)
- Paper: A Comparative Anatomy of Residential REITs and Private Real Estate Markets: Returns, Risks and Distributional Characteristics (John Cotter, Richard W. Roll, 2014). https://doi.org/10.1111/1540-6229.12059
- Found by: openalex (`doi:10.1111/1540-6229.12059`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The paper is mostly descriptive, but its abstract reports strong self-predictability in residential REIT returns, which can be turned into a simple own-return momentum timing rule on a residential REIT ETF. This is implemented from the abstract only, so confidence is low.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use month-end closes; the first decision needs at least 2 month-ends of history. Weight is 1.0 or 0.0.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review reit-selfpredict-timing-cotter-2014 --match yes` (or `--match no --note "..."`)
