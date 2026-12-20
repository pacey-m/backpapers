# Rates Curve (Quality) Factor: Long 5-Year vs Short 30-Year Treasury Futures (`rates-curve-factor-bartram-2021`)

- Outcome: **published** on 2026-12-20 (AI-generated, unverified)
- Paper: Navigating the Factor Zoo Around the World: An Institutional Investor Perspective (Söhnke M. Bartram, Harald Lohre, Peter F. Pope, Ananthalakshmi Ranganathan, 2021). https://doi.org/10.1007/s11573-021-01035-y
- Found by: openalex (`doi:10.1007/s11573-021-01035-y`); text used: open-access PDF (https://link.springer.com/content/pdf/10.1007/s11573-021-01035-y.pdf), read in memory
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The paper is mainly a survey, but its appendix defines concrete multi-asset factor strategies. I implement the rates curve factor (long 5-year, short 30-year Treasury futures, duration-neutral) with CME futures. Commodity momentum, commodity carry and FX carry go into other_strategies.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use only returns, not price levels, because futures prices are back-adjusted. If fewer than 60 sessions are available, skip trading. The strategy is net long duration, so it is not market neutral.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review rates-curve-factor-bartram-2021 --match yes` (or `--match no --note "..."`)
