# January Effect: Emerging minus Developed Country ETFs (`january-em-minus-dm-spread-eduah-2024`)

- Outcome: **published** on 2026-12-21 (AI-generated, unverified)
- Paper: Comparative analysis of stochastic seasonality, January effect and market efficiency between emerging and industrialized markets (Nancy Eduah, Godwin Debrah, Emmanuel Kojo Aidoo, Felix O. Mettle, 2024). https://doi.org/10.1016/j.heliyon.2024.e28301
- Found by: openalex (`doi:10.1016/j.heliyon.2024.e28301`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract describes a January effect in country equity markets, split between emerging and industrialized countries. This can be tested with country ETFs as a January-only long-short spread between emerging and developed markets. The details are assumed because only the abstract was available.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Monthly dates: on the last session of December return the target weights; on the last session of January return all zeros; on every other month-end return zeros. Skip tickers with missing prices by renormalising within each leg.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review january-em-minus-dm-spread-eduah-2024 --match yes` (or `--match no --note "..."`)
