# Lunar Phase Timing of US REITs (`lunar-phase-reit-lee-2014`)

- Outcome: **published** on 2026-12-21 (AI-generated, unverified)
- Paper: Do lunar phases affect US REIT returns? (M-T Lee, M-L Lee, B-H Chiu, C-L Lee, 2014). https://doi.org/10.1080/10293523.2014.11082570
- Found by: openalex (`doi:10.1080/10293523.2014.11082570`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract describes a lunar-cycle calendar effect in REIT returns, which can be computed deterministically from dates and traded on a REIT ETF (VNQ) with daily prices. Only the abstract is available, so the exact phase windows are my assumptions.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use pure math for the phase: days since 2000-01-06 18:14 UTC (JD 2451550.26) modulo 29.530588853. Cash earns nothing. Hold weight 1.0 on waxing days, else 0.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review lunar-phase-reit-lee-2014 --match yes` (or `--match no --note "..."`)
