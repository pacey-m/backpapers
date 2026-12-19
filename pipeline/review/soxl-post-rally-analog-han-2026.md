# SOXL Post-Rally Analog Continuation (`soxl-post-rally-analog-han-2026`)

- Outcome: **published** on 2026-12-19 (AI-generated, unverified)
- Paper: FHAT Technical Note 089: SOXL Dec 17 Outlook (韩英善, 2026). https://doi.org/10.5281/zenodo.25312019
- Found by: openalex (`doi:10.5281/zenodo.25312019`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. Only the abstract is available. It describes conditional paths after a large SOXL rally, built from historical analogs, pivot levels and a volume-based Money Flow Ratio. We test the daily-close part (post-rally analogs with support-based exits) and drop the volume signal.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
The entry rule uses the 10-session lowest close before entry as the support level, but the exit uses the 5-session lowest close including prior days only (exclude today). Use the entry close and entry date supplied by the engine. Return no change on days without a signal.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review soxl-post-rally-analog-han-2026 --match yes` (or `--match no --note "..."`)
