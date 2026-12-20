# Adaptive Asset Allocation with Market-Value-Drifting Weights (`adaptive-allocation-drift-sharpe-2010`)

- Outcome: **published** on 2026-12-20 (AI-generated, unverified)
- Paper: Adaptive Asset Allocation Policies (William F. Sharpe, 2010). https://doi.org/10.2469/faj.v66.n3.3
- Found by: openalex (`doi:10.2469/faj.v66.n3.3`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract describes a policy whose asset-class weights follow the changing market values of the major classes, so it can be proxied with ETFs whose weights drift with their relative price moves. Only the abstract is available, so confidence is low.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use month-end adjusted closes. Growth_i is the price ratio over the last 250 sessions. If any ETF lacks 250 sessions of history, skip trading for that date. Weights sum to 1, long-only.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review adaptive-allocation-drift-sharpe-2010 --match yes` (or `--match no --note "..."`)
