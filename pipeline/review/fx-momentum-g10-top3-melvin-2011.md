# G10 FX 12-Month Momentum, Long Top 3 / Short Bottom 3 (`fx-momentum-g10-top3-melvin-2011`)

- Outcome: **published** on 2026-12-23 (AI-generated, unverified)
- Paper: Active Currency Investing and PerformanceBenchmarks (Michael T. Melvin, Duncan D. Shand, 2011). https://doi.org/10.3905/jpm.2011.37.2.046
- Found by: openalex (`doi:10.3905/jpm.2011.37.2.046`); text used: open-access PDF (https://www.cesifo.org/DocDL/cesifo1_wp3052.pdf), read in memory
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The paper is mainly a benchmarking study, but it spells out the Deutsche Bank G10 momentum factor (12-month return, monthly rank, long top 3, short bottom 3) and describes the carry and trend factors. The momentum rule can be traded directly with G10 currency pairs.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Build currency-vs-USD log returns over 252 weekdays: ln(P_t/P_{t-252}) for CCY_USD pairs, and the negative of that for USD_CCY pairs. USD has a return of 0 and is ranked with the others. Take the top 3 and bottom 3 of the 10 currencies; the USD leg has no instrument, so skip it. Month-end is the last weekday of each month.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review fx-momentum-g10-top3-melvin-2011 --match yes` (or `--match no --note "..."`)
