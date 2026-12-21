# Value-Growth Price Spread Proxy for Market Timing (`value-spread-proxy-timing-kelly-2013`)

- Outcome: **published** on 2026-12-21 (AI-generated, unverified)
- Paper: Market Expectations in the Cross‐Section of Present Values (Bryan Kelly, Seth Pruitt, 2013). https://doi.org/10.1111/jofi.12060
- Found by: openalex (`doi:10.1111/jofi.12060`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The paper's book-to-market factor needs accounting data, which is unavailable. A price-only proxy can still be built: the relative price of value versus growth ETFs stands in for the value spread, and the rule times the equity market with it.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Only use closes up to the decision date. If fewer than 400 sessions of IWD/IWF history are available, hold cash. Use population or sample std consistently; skip if std is 0.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review value-spread-proxy-timing-kelly-2013 --match yes` (or `--match no --note "..."`)
