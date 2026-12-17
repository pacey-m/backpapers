# Green-minus-Brown ESG ETF Spread (`green-minus-brown-etf-archetti-2026`)

- Outcome: **published** on 2026-12-17 (AI-generated, unverified)
- Paper: How Much Sustainability is Really in Stock Prices? (Enrica Archetti, Eva Luetkebohmert, Markus Pelger, Marcus Rockel, 2026). https://doi.org/10.2139/ssrn.7683171
- Found by: ssrn (`doi:10.2139/ssrn.7683171`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The paper is mostly a null result, but it replicates the green-minus-brown sort of Pástor, Stambaugh and Taylor. A coarse long-short ETF version of that sort (ESG-screened US equities against the broad market) can be tested with free daily prices.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
ESGU launched in March 2016, so history exists before 2018. On every month-end return the weights ESGU=+1, SPY=-1.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review green-minus-brown-etf-archetti-2026 --match yes` (or `--match no --note "..."`)
