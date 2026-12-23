# Size-Portfolio Momentum Spread (Small vs Large Caps) (`size-momentum-ls-amelzadeh-2010`)

- Outcome: **published** on 2026-12-23 (AI-generated, unverified)
- Paper: The Return of the Size Anomaly: Evidence from the German Stock Market (Amir Amel‐Zadeh, 2010). https://doi.org/10.1111/j.1468-036x.2010.00581.x
- Found by: openalex (`doi:10.1111/j.1468-036x.2010.00581.x`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract describes momentum across size portfolios and a size effect conditional on past performance. A long-short rotation between small-cap and large-cap US ETFs, driven by their past relative performance, is a testable proxy; confidence is low because only the abstract was available.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
126 sessions approximates 6 months. Take the first decision once 126 sessions of history exist. Ties go to SPY long.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review size-momentum-ls-amelzadeh-2010 --match yes` (or `--match no --note "..."`)
