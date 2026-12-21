# Adaptive REIT Autocorrelation Rule (`reit-autocorr-adaptive-zhou-2013`)

- Outcome: **published** on 2026-12-21 (AI-generated, unverified)
- Paper: Adaptive market hypothesis: evidence from the REIT market (Jian Zhou, Jin Man Lee, 2013). https://doi.org/10.1080/09603107.2013.844326
- Found by: openalex (`doi:10.1080/09603107.2013.844326`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract shows that REIT returns carry time-varying serial dependence. Only the abstract is available, so I implemented a rolling-autocorrelation rule on a REIT ETF that follows or fades the last return depending on the estimated sign of the dependence.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Build weekly closes from the daily history (about 700 sessions covers 104 weeks). If fewer than 105 weekly closes are available, hold cash.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review reit-autocorr-adaptive-zhou-2013 --match yes` (or `--match no --note "..."`)
