# Filter-Rule Timing of the REIT Market (`reit-filter-timing-muhlhofer-2017`)

- Outcome: **published** on 2026-12-20 (AI-generated, unverified)
- Paper: They Would If They Could: Assessing the Bindingness of the Property Holding Constraints for REITs (Tobias Mühlhofer, 2017). https://doi.org/10.1111/1540-6229.12141
- Found by: openalex (`doi:10.1111/1540-6229.12141`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract describes filter-based market timing on property, which can be approximated by a filter rule on a listed REIT ETF using daily closes. The paper's filter size and details are not in the abstract, so they are filled with standard choices and the confidence is low.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Replay the filter over the available history on each call to get the state. Weights are 1.0 or 0.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review reit-filter-timing-muhlhofer-2017 --match yes` (or `--match no --note "..."`)
