# Contrarian SPY Timing from the VIX Term Structure (`vix-term-structure-contrarian-fassas-2019`)

- Outcome: **published** on 2026-12-24 (AI-generated, unverified)
- Paper: VIX Futures as a Market Timing Indicator (Athanasios Fassas, Nikolas L. Hourvouliades, 2019). https://doi.org/10.3390/jrfm12030113
- Found by: openalex (`doi:10.3390/jrfm12030113`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract describes a contrarian equity timing rule based on the shape of the VIX futures term structure. VIX futures are not in the engine, so the VIX / 3-month VIX index ratio (^VIX over ^VIX3M) is used as a free daily proxy for term-structure slope, with SPY as the traded asset.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Align the three series on common dates and drop days where ^VIX3M is missing. State (long or flat) is derived from the current position; with no position, enter only if r > 1.0. Hysteresis band: exit when r < 0.95.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review vix-term-structure-contrarian-fassas-2019 --match yes` (or `--match no --note "..."`)
