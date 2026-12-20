# Monday Effect in Small Caps (Short IWM, Long SPY over Monday) (`monday-smallcap-spread-bakar-2014`)

- Outcome: **published** on 2026-12-19 (AI-generated, unverified)
- Paper: Does Mood Explain the Monday Effect? (Azizah Abu Bakar, Antonios Siganos, Evangelos Vagenas‐Nanos, 2014). https://doi.org/10.1002/for.2305
- Found by: openalex (`doi:10.1002/for.2305`); text used: abstract only (open-access PDF: HTTP 403 for https://onlinelibrary.wiley.com/doi/pdfdirect/10.1002/for.2305)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The Facebook mood data is not available, but the paper's tradable core is a negative Monday return that is stronger in small-cap indices. That can be tested with ETFs as a Monday-only IWM-minus-SPY spread.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Position is held only Friday close to Monday close. Decision on the last session of a week sets the target weights to -0.5 IWM / +0.5 SPY (fills next close, which is the Friday close if decided Thursday). Simplest implementation: on Thursday set the weights, on Friday set them to zero, and on all other days set zero. Handle holidays by checking weekday of the next session.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review monday-smallcap-spread-bakar-2014 --match yes` (or `--match no --note "..."`)
