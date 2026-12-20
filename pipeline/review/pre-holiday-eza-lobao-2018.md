# Pre-Holiday Effect on South Africa ETF (EZA) (`pre-holiday-eza-lobao-2018`)

- Outcome: **published** on 2026-12-20 (AI-generated, unverified)
- Paper: Are African Stock Markets Inefficient? New Evidence on Seasonal Anomalies (Júlio Lob�ão, 2018). https://doi.org/10.2478/saeb-2018-0023
- Found by: openalex (`doi:10.2478/saeb-2018-0023#pre-holiday-effect-on-eza`); text used: abstract only (no open full text)
- One of several strategies in this paper: Pre-holiday effect on EZA: Long EZA from the close before each NYSE holiday for one session, and in cash otherwise. Daily rebalance, using NYSE holidays as a proxy for the paper's local-holiday effect.
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The pre-holiday effect can be tested with daily closes of EZA (South Africa ETF) around NYSE holidays, a distinct calendar signal from the main entry. Only the abstract is available, so details are assumed.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Identify NYSE holidays as weekdays missing from the session calendar. Decision on the last session before such a gap: weight 1.0. Next session: weight 0. Optionally treat the return of the session following the decision as the held return given next-close execution. Do not use history before it is available.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review pre-holiday-eza-lobao-2018 --match yes` (or `--match no --note "..."`)
