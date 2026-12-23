# Dollar-Trend Conditioned EM-minus-US Equity Spread (`dollar-trend-em-us-spread-bruno-2019`)

- Outcome: **published** on 2026-12-23 (AI-generated, unverified)
- Paper: Currency Depreciation and Emerging Market Corporate Distress (Valentina Giulia Bruno, Hyun Song Shin, 2019). https://doi.org/10.1287/mnsc.2018.3280
- Found by: openalex (`doi:10.1287/mnsc.2018.3280`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract links dollar strength to the vulnerability of emerging market firms, which can be tested as a dollar-trend rule on an EM-versus-US equity spread. Only the abstract was available, so the implementation is a loose proxy.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use adjusted closes only. UUP return = close[t]/close[t-63]-1 on the decision date. If there is not enough history, return no positions. UUP weight must be 0.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review dollar-trend-em-us-spread-bruno-2019 --match yes` (or `--match no --note "..."`)
