# G10 FX Carry with a Liquidity-Stress Filter (`carry-liquidity-stress-filter-mancini-2013`)

- Outcome: **failed** on 2026-12-18 (AI-generated, unverified)
- Paper: Liquidity in the Foreign Exchange Market: Measurement, Commonality, and Risk Premiums (Loriano Mancini, Angelo Ranaldo, Jan Wrampelmeyer, 2013). https://doi.org/10.1111/jofi.12053
- Found by: openalex (`doi:10.1111/jofi.12053`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract's tradable idea is the G10 FX carry trade and its exposure to liquidity risk. Carry with a liquidity-stress filter can be built from daily G10 pairs and their interest-rate differences, with realised FX volatility standing in for the paper's intraday liquidity measure.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use the engine's annual interest-rate difference per pair. If fewer than 260 sessions of stress-proxy history are available, treat stress as off. Weights for the six selected currencies are 0.25 in absolute value, and the other three are 0.

## Validation
- Code attempts: 2 (passed on the first try: no)
- Attempt 1 failed: validation: validation did not finish within 900 s; weights() is too slow or never returns
- Attempt 2 failed: validation: validation did not finish within 900 s; weights() is too slow or never returns

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review carry-liquidity-stress-filter-mancini-2013 --match yes` (or `--match no --note "..."`)
