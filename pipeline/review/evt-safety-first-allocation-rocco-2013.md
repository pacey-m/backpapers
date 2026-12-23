# EVT Tail-Risk Safety-First Multi-Asset Allocation (`evt-safety-first-allocation-rocco-2013`)

- Outcome: **published** on 2026-12-23 (AI-generated, unverified)
- Paper: EXTREME VALUE THEORY IN FINANCE: A SURVEY (Marco Rocco, 2013). https://doi.org/10.1111/j.1467-6419.2012.00744.x
- Found by: openalex (`doi:10.1111/j.1467-6419.2012.00744.x`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. Only the abstract is available, but it mentions safety-first asset allocation using extreme-value tail risk. That can be implemented as a monthly multi-asset allocation using a peaks-over-threshold tail-loss estimate per ETF, with low confidence.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Requires about 500 sessions of history; ETFs with fewer returns are excluded. If the excess variance is 0 or there are fewer than 10 exceedances, fall back to the empirical 99% ES of the window. Floor ES at a small positive number to avoid dividing by zero. Cash is the remainder and earns nothing.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review evt-safety-first-allocation-rocco-2013 --match yes` (or `--match no --note "..."`)
