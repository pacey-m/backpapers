# Liquidity-Sweep Pullback Continuation (GBPUSD 30m) (`sweep-pullback-continuation-caldin-2026`)

- Outcome: **failed** on 2026-12-15 (AI-generated, unverified)
- Paper: CHAMPION PIPELINE v2 #5460: FAILS_BENCH — TG AUTO: CHAMPION PIPELINE v2 #5458: IMPROVES — TG AUTO: CHAMPION PIPELINE v2 #5 — E8 Intelligence Research (Andrew Stewart Caldin, 2026). https://doi.org/10.5281/zenodo.24300553
- Found by: openalex (`doi:10.5281/zenodo.24300553`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract names a tradable intraday forex rule (pullback continuation after a liquidity sweep) on GBPUSD and USDCAD with 5, 15 and 30 minute bars, which the intraday forex engine can run. Only the abstract is available, so the details are our assumptions and confidence is low.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Aggregate to 30-minute bars on the NY 17:00-17:00 session. Track one pending setup (direction, stop level, pullback level, bars remaining) and one open position (entry price, stop, target, bars held) in state. If a sweep bar has a range of zero, skip it. The 20-bar lookback excludes the sweep bar itself.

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
      `python -m pipeline review sweep-pullback-continuation-caldin-2026 --match yes` (or `--match no --note "..."`)
