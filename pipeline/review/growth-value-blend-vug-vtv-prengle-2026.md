# Value-Leaning Growth/Value Blend (40% VUG / 60% VTV) (`growth-value-blend-vug-vtv-prengle-2026`)

- Outcome: **published** on 2026-12-18 (AI-generated, unverified)
- Paper: Two Halves, One Index: Testing Whether a Growth/Value Split of the S&P 500 Escapes the Index's Concentration (Scott H. Prengle, 2026). https://doi.org/10.5281/zenodo.24352063
- Found by: openalex (`doi:10.5281/zenodo.24352063`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract describes a fixed 40% VUG / 60% VTV blend rebalanced annually, which can be computed from daily ETF closes. It is a passive allocation that mostly repeats the S&P 500, but the instructions say to build such papers anyway, and the S&P blend (IVW/IVE) and a long-short concentration spread are testable.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Weights 0.4/0.6 always. If the framework cannot return no-change on monthly dates, return target weights each month-end. VUG and VTV both exist since 2004.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review growth-value-blend-vug-vtv-prengle-2026 --match yes` (or `--match no --note "..."`)
