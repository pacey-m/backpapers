# Value and Momentum as a System (Japan-inclusive country ETF proxy) (`value-momentum-system-japan-asness-2011`)

- Outcome: **published** on 2026-12-19 (AI-generated, unverified)
- Paper: Momentum in Japan: The Exception that Provesthe Rule (Clifford S. Asness, 2011). https://doi.org/10.3905/jpm.2011.37.4.067
- Found by: openalex (`doi:10.3905/jpm.2011.37.4.067`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. Only the abstract is available. It argues that momentum and value must be run together as a system. A price-only proxy can be tested with a long-short country-ETF portfolio that includes Japan (EWJ), combining 12-1 momentum with a long-term-reversal value proxy.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use about 700 sessions of history; the value signal needs about 630 sessions, so ETFs without that history have no score and are excluded from the ranking. Month-end close = last session of the month; use positional offsets of 21 sessions per month. Z-score ranks cross-sectionally per date.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review value-momentum-system-japan-asness-2011 --match yes` (or `--match no --note "..."`)
