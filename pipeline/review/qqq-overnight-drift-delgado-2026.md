# QQQ Overnight Return Capture (`qqq-overnight-drift-delgado-2026`)

- Outcome: **published** on 2026-12-14 (AI-generated, unverified)
- Paper: The Overnight Effect Does Not Survive The Sequential Test: Evidence From Development, Validation, And Out-Of-Sample Evaluation In U.S. Futures And ETFs (José Enrique Delgado, 2026). https://doi.org/10.2139/ssrn.7761659
- Found by: ssrn (`doi:10.2139/ssrn.7761659`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract names a testable rule: hold QQQ only overnight, from the close to the next open. The paper's futures and time-window candidates are not testable here, but the QQQ overnight leg works as an intraday ETF strategy.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Two decision times per day: 'close-1' (buy to weight 1.0) and '09:30' (go flat). On the first day there is no position to exit. Hold no position during regular hours. If the 09:30 exit fill falls on the next session after a weekend or holiday, that is expected: the position carries over the gap.

## Validation
- Code attempts: 2 (passed on the first try: no)
- Attempt 1 failed: interface: decision time 09:30 is outside 09:31-16:00 (regular trading hours, US Eastern)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review qqq-overnight-drift-delgado-2026 --match yes` (or `--match no --note "..."`)
