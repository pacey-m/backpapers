# January Effect on Greek Equities (GREK) (`january-effect-greece-grek-vasileiou-2015`)

- Outcome: **published** on 2026-12-19 (AI-generated, unverified)
- Paper: Does the financial crisis influence the month and the trading month effects? Evidence from the Athens Stock Exchange (Evangelos Vasileiou, Aristeidis Samitas, 2015). https://doi.org/10.1108/sef-01-2014-0002
- Found by: openalex (`doi:10.1108/sef-01-2014-0002`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract describes a January (month-of-year) effect on the Greek equity index. This can be tested with a Greece country ETF as a calendar rule, with details filled in as assumptions.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Month-end means the last NYSE session of the month. At the December month-end, hold weight 1.0 in GREK. At all other month-ends, hold weight 0.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review january-effect-greece-grek-vasileiou-2015 --match yes` (or `--match no --note "..."`)
