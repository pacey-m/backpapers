# Keynes-Style Small-Cap Value Tilt (Small Value minus Large Growth) (`small-value-tilt-spread-chambers-2015`)

- Outcome: **published** on 2026-12-22 (AI-generated, unverified)
- Paper: Keynes the Stock Market Investor: A Quantitative Analysis (David Chambers, Elroy Dimson, Justin Foo, 2015). https://doi.org/10.1017/s0022109015000186
- Found by: openalex (`doi:10.1017/s0022109015000186`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract says Keynes's later performance came from pronounced size and value tilts. That can be tested as a small-value versus large-growth ETF spread using daily prices, though only as a loose proxy since only the abstract is available.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Constant weights +1 IWN, -1 IWF, re-set at each month-end. The first decision is at the first month-end after warm-up data is available.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review small-value-tilt-spread-chambers-2015 --match yes` (or `--match no --note "..."`)
