# Variance Risk Premium Timing with a Model-Based Expected Variance (close-only proxy) (`vrp-timing-har-spy-li-2026`)

- Outcome: **published** on 2026-12-23 (AI-generated, unverified)
- Paper: Restoring Predictability: A Variance Risk Premium Modified for Overnight Returns (Zhenxiong Li, Xingzhi Yao, Marwan Izzeldin, 2026). https://doi.org/10.1002/for.70237
- Found by: openalex (`doi:10.1002/for.70237`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. Only the abstract is available. It describes a variance-risk-premium predictor of market returns whose core idea (separating overnight from daytime variance) cannot be built from daily closes. A loose proxy using VIX and SPY closes can still be traded, so I derived a low-confidence version.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
VIX has weight 0 always. Use only data up to and including the decision date. The 500-session median window includes the current VRP. Align SPY and VIX dates by inner join and forward-fill VIX if a date is missing.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review vrp-timing-har-spy-li-2026 --match yes` (or `--match no --note "..."`)
