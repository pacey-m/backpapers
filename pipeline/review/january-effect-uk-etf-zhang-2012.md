# UK January Effect (Long EWU in January Only) (`january-effect-uk-etf-zhang-2012`)

- Outcome: **published** on 2026-12-22 (AI-generated, unverified)
- Paper: Are Monthly Seasonals Real? A Three Century Perspective (Cherry Yi Zhang, Ben Jacobsen, 2012). https://doi.org/10.1093/rof/rfs035
- Found by: openalex (`doi:10.1093/rof/rfs035`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract only says that monthly seasonals such as the January effect are sample specific in UK stock returns. The most testable rule it describes is the January effect, which I implemented on a UK equity ETF using the standard long-January, flat-otherwise form. Confidence is low because only the abstract was available.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Weight is 1.0 if the decision date is the last session of December, 0 if it is the last session of January, and otherwise carries over the previous weight. Equivalently, hold 1.0 exactly when the decision month is December. At the first decision, start flat.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review january-effect-uk-etf-zhang-2012 --match yes` (or `--match no --note "..."`)
