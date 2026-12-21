# Variance Premium Timing of the S&P 500 (`vp-timing-drechsler-2010`)

- Outcome: **published** on 2026-12-21 (AI-generated, unverified)
- Paper: What's Vol Got to Do with It (Itamar Drechsler, Amir Yaron, 2010). https://doi.org/10.1093/rfs/hhq085
- Found by: openalex (`doi:10.1093/rfs/hhq085`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract defines the variance premium as squared VIX minus expected realized variance and says it predicts returns. That can be built from ^VIX and SPY daily closes as a timing rule, with details filled in by assumption.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Align SPY and ^VIX on common dates and drop NaNs. Need at least 521 sessions of history; if there is less, hold cash. Weight on ^VIX must be 0.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review vp-timing-drechsler-2010 --match yes` (or `--match no --note "..."`)
