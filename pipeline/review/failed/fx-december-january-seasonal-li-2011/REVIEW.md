# G10 Currency December Strength / January Reversal (`fx-december-january-seasonal-li-2011`)

- Outcome: **failed** on 2026-12-19 (AI-generated, unverified)
- Paper: Monthly seasonality in currency returns: 1972-2010 (Bin Li, Benjamín Liu, Robert J. Bianchi, Jen‐Je Su, 2011). http://hdl.handle.net/10072/42725
- Found by: openalex (`title:monthly seasonality in currency returns 1972 2010`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract describes a monthly calendar effect in G10 currencies versus USD (long in December, reversal in January), which can be traded directly with the engine's forex pairs.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Decision on the last session of November sets December weights; on the last session of December sets January weights; on the last session of January go flat; other months zero weights. Sign convention: +1/7 for EUR_USD, GBP_USD, AUD_USD, NZD_USD and -1/7 for USD_JPY, USD_CHF, USD_CAD in December; reversed in January.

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
      `python -m pipeline review fx-december-january-seasonal-li-2011 --match yes` (or `--match no --note "..."`)
