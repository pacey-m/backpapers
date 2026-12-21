# Tactical Asset Allocation Revisited: 13 Asset Classes with 10-Month Moving Average (`gtaa-13-asset-faber-2018`)

- Outcome: **published** on 2026-12-21 (AI-generated, unverified)
- Paper: A Quantitative Approach to Tactical Asset Allocation Revisited 10 Years Later (Meb Faber, 2018). https://doi.org/10.3905/jpm.2018.44.2.156
- Found by: openalex (`doi:10.3905/jpm.2018.44.2.156`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract describes the 10-month moving-average timing rule and an extension to more asset classes, which can be tested with ETF month-end closes. I implemented the 13-asset-class version, which differs from the existing 5-asset entry.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Month-end close = last session of each calendar month. Use the 10 most recent month-end closes, including the current decision date's close. If an ETF has fewer than 10 month-ends of history, give it weight 0.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review gtaa-13-asset-faber-2018 --match yes` (or `--match no --note "..."`)
