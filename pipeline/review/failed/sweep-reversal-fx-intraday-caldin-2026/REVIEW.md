# Intraday Liquidity-Sweep Reversal on G10 FX Pairs (`sweep-reversal-fx-intraday-caldin-2026`)

- Outcome: **failed** on 2026-12-17 (AI-generated, unverified)
- Paper: LAB #5481 NEUTRAL: TG AUTO: CHAMPION PIPELINE v2 #5480: FAILS_BENCH — TG AUTO: CHAMPION PIPELINE v2 #5476: IMPROVES — T — E8 Intelligence Research (Andrew Stewart Caldin, 2026). https://doi.org/10.5281/zenodo.24360654
- Found by: openalex (`doi:10.5281/zenodo.24360654`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract describes a liquidity-sweep reversal rule on G10 forex pairs in intraday bars. It gives no exact parameters, so I implemented a standard version with assumed values. The abstract's own figures are all negative net of costs, so this is a test of a rule that has not been shown to work.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Aggregate to 15-minute bars in New York time. Use bar high/low/close for the sweep test. Exits take precedence over entries on the same bar. Flat all positions at 16:45. The 48-bar lookback can span the previous session; skip a bar if fewer than 48 prior bars exist.

## Validation
- Code attempts: 4 (passed on the first try: no)
- Attempt 1 failed: validation: validation did not finish within 900 s; weights() is too slow or never returns
- Attempt 2 failed: validation: validation did not finish within 900 s; weights() is too slow or never returns
- Attempt 3 failed: validation: validation did not finish within 900 s; weights() is too slow or never returns
- Attempt 4 failed: validation: validation did not finish within 900 s; weights() is too slow or never returns

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review sweep-reversal-fx-intraday-caldin-2026 --match yes` (or `--match no --note "..."`)
