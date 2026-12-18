# SPY RSI and VIX Gate for Short-Volatility Exposure (`rsi-vix-gate-short-vol-owen-2026`)

- Outcome: **published** on 2026-12-18 (AI-generated, unverified)
- Paper: Forecasting and Filtering Volatility: Path Information and False-Alarm Control in Volatility Markets (Kaleb Owen, 2026). https://doi.org/10.6084/m9.figshare.35342701.v1
- Found by: openalex (`doi:10.6084/m9.figshare.35342701.v1`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. Only the abstract is available. It finds that the SPY RSI helps forecast VIX changes, so I built a simple rule that holds short-volatility exposure through SVXY, gated by the RSI and the VIX level, from the abstract only.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Warm up RSI with at least 100 sessions of history. If any input is NaN on the decision date, return weight 0. SVXY history from 2011 is sufficient.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review rsi-vix-gate-short-vol-owen-2026 --match yes` (or `--match no --note "..."`)
