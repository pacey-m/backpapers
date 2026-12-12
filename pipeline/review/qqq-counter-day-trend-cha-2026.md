# QQQ 20-Day Trend Entered After a Counter-Trend Day (`qqq-counter-day-trend-cha-2026`)

- Outcome: **published** on 2026-12-12 (AI-generated, unverified)
- Paper: Does Option Gamma Exposure Add Anything to a Trend Rule? A Daily Test on QQQ, 2018 to 2026 (Taeheon Cha, 2026). https://doi.org/10.2139/ssrn.7715198
- Found by: ssrn (`doi:10.2139/ssrn.7715198`); text used: abstract only (no open full text)
- Model: claude-opus-5-5
- Decision: replicate. The paper's main rule needs a gamma-exposure signal built from S&P 500 index option quotes and open interest, which no free daily price series provides. The abstract also documents a price-only comparison rule on QQQ: trade the 20-day trend only after a day that moved against it. That rule can be computed from QQQ daily closes, so we test it, with low confidence.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Return weight 0 until at least 21 closes are available. Use strict inequalities: a zero 20-day or 1-day return means cash. Return the full target weight every day (rebalance D); do not use 'no change'.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review qqq-counter-day-trend-cha-2026 --match yes` (or `--match no --note "..."`)
