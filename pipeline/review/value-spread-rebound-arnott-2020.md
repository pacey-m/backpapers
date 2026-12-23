# Value-Minus-Growth Rebound After Relative Cheapening (`value-spread-rebound-arnott-2020`)

- Outcome: **published** on 2026-12-23 (AI-generated, unverified)
- Paper: Reports of Value’s Death May Be Greatly Exaggerated (Robert D. mname Arnott, Campbell R. Harvey, Vitali mname Kalesnik, Juhani T. Linnainmaa, 2020). https://doi.org/10.1080/0015198x.2020.1842704
- Found by: openalex (`doi:10.1080/0015198x.2020.1842704`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract's core idea is that the value-minus-growth factor is cheap when its relative valuation has collapsed and should recover. Price-only ETFs can test this by taking the trailing relative performance of value over growth as a stand-in for valuation-spread compression. Accounting data is not available, so this is a loose proxy.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Need at least 505 sessions of history before the first signal; before that return zero weights. Use month-end sessions for decisions. Weights sum of absolute values is 1.0.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review value-spread-rebound-arnott-2020 --match yes` (or `--match no --note "..."`)
