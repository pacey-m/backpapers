# Stable/Deviant Inflation-Expectation State Allocation to Real Assets (`inflation-state-real-assets-simonian-2018`)

- Outcome: **published** on 2026-12-21 (AI-generated, unverified)
- Paper: Great Expectations: A Tactical Asset Allocation Framework for Diversified Real Asset Portfolios (Joseph Simonian, Chenwei Wu, 2018). https://doi.org/10.3905/jpm.2018.45.2.038
- Found by: openalex (`doi:10.3905/jpm.2018.45.2.038`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. Only the abstract is available. It describes a state-based (stable versus deviant inflation expectations) tactical allocation to real assets, which I approximate with a breakeven proxy built from TIP/IEF and ETF price data.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use daily closes up to the month-end decision date. B needs at least 252 sessions of history. If DBC or any ETF lacks history, hold cash. Population std is fine for z.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review inflation-state-real-assets-simonian-2018 --match yes` (or `--match no --note "..."`)
