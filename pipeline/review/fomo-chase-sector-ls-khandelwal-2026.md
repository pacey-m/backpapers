# FOMO Chasing With Euphoria Filter on Sector ETFs (`fomo-chase-sector-ls-khandelwal-2026`)

- Outcome: **published** on 2026-12-17 (AI-generated, unverified)
- Paper: The FOMO Cycle: How Fear of Missing Out Influences Financial Markets Archie Khandelwal (Archie Khandelwal, 2026). https://doi.org/10.36676/jmk.v6.i2.211
- Found by: openalex (`doi:10.36676/jmk.v6.i2.211`); text used: abstract only (open-access PDF: HTTP 403 for https://jmk.datatablets.com/index.php/j/article/download/211/229)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The paper is a conceptual behavioural-finance piece on FOMO with no explicit rule. I derived a testable trend-chasing rule with a euphoria filter from the abstract alone, at low confidence.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use the std of the last 50 closes with ddof=0. If the std is 0, treat z as 0. Skip a sector if it has insufficient history. The shorts are the bottom 3 by return regardless of the filter.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review fomo-chase-sector-ls-khandelwal-2026 --match yes` (or `--match no --note "..."`)
