# Autumn Winter-Blues Seasonal on Equity Index Futures (`sad-autumn-winter-es-futures-kaplanski-2012`)

- Outcome: **published** on 2026-12-23 (AI-generated, unverified)
- Paper: Do Happy People Make Optimistic Investors? (Guy Kaplanski, Haim Levy, Chris Veld, Yulia V. Veld‐Merkoulova, 2012). https://doi.org/10.1017/s0022109014000416
- Found by: openalex (`doi:10.1017/s0022109014000416`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The survey itself is not a strategy, but its seasonal-affective-disorder finding (lower return expectations in autumn) implies a calendar rule that can be tested with equity index futures. It is implemented from the abstract only, with low confidence.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use fixed calendar dates (month/day), not astronomical computation. Hold the target weight each day; flat means weight 0. The first decision is simply the weight for its date.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review sad-autumn-winter-es-futures-kaplanski-2012 --match yes` (or `--match no --note "..."`)
