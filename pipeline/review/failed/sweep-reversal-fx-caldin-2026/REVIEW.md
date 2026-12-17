# Liquidity Sweep Reversal on G10 FX Hourly Bars (`sweep-reversal-fx-caldin-2026`)

- Outcome: **failed** on 2026-12-17 (AI-generated, unverified)
- Paper: LAB #5486 NEUTRAL: TG AUTO: CHAMPION PIPELINE v2 #5485: FAILS_BENCH — TG AUTO: BASE 44 ORDER: Prepare WP-248 based on r — E8 Intelligence Research (Andrew Stewart Caldin, 2026). https://doi.org/10.5281/zenodo.24361017
- Found by: openalex (`doi:10.5281/zenodo.24361017`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract names a 'sweep_reversal' engine (fade a liquidity sweep of a prior high or low) tested on FX and gold intraday bars, and the idea can be implemented on forex intraday bars. All details are assumed, and the paper itself reports the strategy failing its own bar.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use 60-minute bars with highs and lows. Compare the last completed bar against the previous 24 bars, excluding the signal bar itself. Track entry time and sweep extreme per pair. Force flat at the 16:00 decision.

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
      `python -m pipeline review sweep-reversal-fx-caldin-2026 --match yes` (or `--match no --note "..."`)
