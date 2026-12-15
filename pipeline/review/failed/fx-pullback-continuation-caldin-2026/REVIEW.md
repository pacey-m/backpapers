# FX Pullback Continuation After Sweep (daily proxy) (`fx-pullback-continuation-caldin-2026`)

- Outcome: **failed** on 2026-12-15 (AI-generated, unverified)
- Paper: CHAMPION PIPELINE v2 #5466: FAILS_BENCH — LEDGER BENCH: bash /opt/excalibur/fable_staging/329109e4cd/apply.sh # Fable bui — E8 Intelligence Research (Andrew Stewart Caldin, 2026). https://doi.org/10.5281/zenodo.24332727
- Found by: openalex (`doi:10.5281/zenodo.24332727`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract is a negative-result log for a 'pullback_continuation' engine on four FX pairs and gives no exact rules. A daily close-based pullback-in-trend rule on the same pairs can approximate it, so it is replicated with low confidence.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Keep per-pair entry date and entry price state. 'Within the last 5 sessions' means any of the last 5 closes (t-4..t) was below the min of the 5 closes preceding that day. Stop uses the 14-day mean of |daily close change| at entry time. Return no change on days without a signal.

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
      `python -m pipeline review fx-pullback-continuation-caldin-2026 --match yes` (or `--match no --note "..."`)
