# Segment-Wise Country ETF Momentum (Developed vs Emerging) (`segmented-country-momentum-karolyi-2018`)

- Outcome: **published** on 2026-12-23 (AI-generated, unverified)
- Paper: A New Partial-Segmentation Approach to Modeling International Stock Returns (George Andrew Karolyi, Ying Wu, 2018). https://doi.org/10.1017/s0022109017001016
- Found by: openalex (`doi:10.1017/s0022109017001016`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. Only the abstract is available. It describes international size, value and momentum factors built with country and market accessibility in mind. Only the momentum factor can be tested from free prices, so I implement it as country-ETF momentum long-short, run separately within developed and emerging segments.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
If a segment has fewer than 6 ETFs with valid history on a date, use top/bottom floor(n/2) capped at 3, with weight 1/12 each. Ensure the weights stay within gross <= 1.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review segmented-country-momentum-karolyi-2018 --match yes` (or `--match no --note "..."`)
